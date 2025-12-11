import click
import os
import json
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm

from .models import VaultData, Category, Preset, CategoryType
from .lib import PromptForgeLib
from .data import save_vault, load_vault
from .defaults import DEFAULT_CATEGORIES
from .crypto import decrypt_vault

console = Console()
VAULT_FILE = "vault.enc"

@click.group()
def cli():
    """SDXL Prompt Forge - Offline Encrypted Prompt Generator"""
    pass

def get_passphrase():
    return os.environ.get("PROMPT_FORGE_PASS") or Prompt.ask("Enter Vault Passphrase", password=True)

@cli.command()
@click.option('--force', is_flag=True, help="Overwrite existing vault")
def init(force):
    """Initialize a new encrypted vault."""
    if os.path.exists(VAULT_FILE) and not force:
        console.print("[red]Vault already exists. Use --force to overwrite.[/red]")
        return

    passphrase = os.environ.get("PROMPT_FORGE_PASS")
    if not passphrase:
        passphrase = Prompt.ask("Choose a strong passphrase", password=True)
        confirm = Prompt.ask("Confirm passphrase", password=True)
        
        if passphrase != confirm:
            console.print("[red]Passphrases do not match![/red]")
            return

    vault = VaultData()
    save_vault(vault, passphrase, VAULT_FILE)
    console.print("[green]Vault initialized successfully![/green]")

@cli.command()
@click.option('--no-defaults', is_flag=True, help="Skip default categories")
def seed(no_defaults):
    """Seed the vault with default categories."""
    passphrase = get_passphrase()
    try:
        vault = load_vault(passphrase, VAULT_FILE)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        return

    lib = PromptForgeLib(vault)
    
    if not no_defaults:
        count = 0
        for cat_data in DEFAULT_CATEGORIES:
            # Check if exists
            existing = lib.get_category_by_name(cat_data["name"])
            if not existing:
                cat = lib.add_category(cat_data["name"], cat_data["type"])
                for entry_txt in cat_data["entries"]:
                    lib.add_entry(cat.id, entry_txt)
                count += 1
                console.print(f"Added category: {cat_data['name']}")
        
        if count > 0:
            save_vault(vault, passphrase, VAULT_FILE)
            console.print(f"[green]Seeded {count} categories.[/green]")
        else:
            console.print("[yellow]No new categories to add.[/yellow]")

@cli.command()
@click.option('--count', default=1, help="Number of prompts to generate")
@click.option('--mode', type=click.Choice(['all', 'male', 'epic']), default='all')
def generate(count, mode):
    """Generate random prompts."""
    passphrase = get_passphrase()
    try:
        vault = load_vault(passphrase, VAULT_FILE)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        return

    lib = PromptForgeLib(vault)
    
    # Mode filtering could be implemented by dynamically disabling categories
    # For now, we trust the randomizer.
    # To implement Mode properly in lib.py, we would inspect category types.
    
    # Hacky mode filter
    if mode != 'all':
        for cat in vault.categories:
            if mode == 'male':
                # Enable subjects, styles, lighting, intimacy. Disable epic?
                if cat.type == CategoryType.MODE_SPECIFIC and "Epic" in cat.name:
                    cat.enabled = False
            elif mode == 'epic':
                # Enable epic, environment, lighting. Disable intimacy?
                if cat.type == CategoryType.MODE_SPECIFIC and "Intimacy" in cat.name:
                    cat.enabled = False
    
    results = lib.generate_batch(count)
    
    for idx, res in enumerate(results):
        console.print(f"\n[bold cyan]Prompt {idx+1}:[/bold cyan]")
        console.print(f"[white]{res['prompt']}[/white]")
        if res['negative_prompt']:
             console.print(f"[red]Negative:[/red] {res['negative_prompt']}")
        # console.print(f"[dim]Meta: {res['meta']}[/dim]")

@cli.command()
def categories():
    """List categories."""
    passphrase = get_passphrase()
    try:
        vault = load_vault(passphrase, VAULT_FILE)
    except Exception:
        console.print("[red]Auth failed[/red]")
        return

    table = Table(title="Categories")
    table.add_column("Name")
    table.add_column("Entries")
    table.add_column("Type")
    
    for cat in vault.categories:
        table.add_row(cat.name, str(len(cat.entries)), cat.type)
        
    console.print(table)

@cli.command()
@click.option('--out', default='wildcards', help="Output directory")
def export_wildcards(out):
    """Export categories as Automatic1111 wildcards."""
    passphrase = get_passphrase()
    try:
        vault = load_vault(passphrase, VAULT_FILE)
    except Exception:
        console.print("[red]Auth failed[/red]")
        return
        
    lib = PromptForgeLib(vault)
    lib.export_wildcards(out)
    console.print(f"[green]Wildcards exported to {out}/[/green]")

@cli.command()
@click.option('--count', default=100)
@click.option('--out', default='dataset.txt')
def export_dataset(count, out):
    """Generate a dataset text file."""
    passphrase = get_passphrase()
    try:
        vault = load_vault(passphrase, VAULT_FILE)
    except Exception:
        console.print("[red]Auth failed[/red]")
        return

    lib = PromptForgeLib(vault)
    captions = lib.generate_dataset_captions(count)
    
    with open(out, 'w', encoding='utf-8') as f:
        for cap in captions:
            f.write(cap + "\n")
    console.print(f"[green]Dataset exported to {out} ({count} lines)[/green]")

@cli.command()
@click.option('--file', required=True, help="Path to CSV file (Format: category,text,tags,weight)")
def import_csv(file):
    """Import entries from a CSV file."""
    import csv
    passphrase = get_passphrase()
    try:
        vault = load_vault(passphrase, VAULT_FILE)
    except Exception:
        console.print("[red]Auth failed[/red]")
        return
        
    lib = PromptForgeLib(vault)
    count = 0
    
    with open(file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 2: continue
            cat_name = row[0].strip()
            text = row[1].strip()
            tags = row[2].split('|') if len(row) > 2 else []
            weight = float(row[3]) if len(row) > 3 else 1.0
            
            # Find/Create Category
            cat = lib.get_category_by_name(cat_name)
            if not cat:
                cat = lib.add_category(cat_name)
            
            # Add entry
            entry = lib.add_entry(cat.id, text, tags)
            entry.weight = weight
            count += 1
            
    save_vault(vault, passphrase, VAULT_FILE)
    console.print(f"[green]Imported {count} entries successfully.[/green]")

@cli.command()
def web():
    """Launch the Web UI."""
    console.print("[green]Launching Web UI at http://127.0.0.1:8000[/green]")
    console.print("[yellow]Press Ctrl+C to stop.[/yellow]")
    import uvicorn
    # Import the app object path string for reload support, or pass the app instance.
    # Passing app instance is easier if not reloading.
    from .web.app import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")


if __name__ == '__main__':
    cli()
