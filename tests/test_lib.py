import pytest
from prompt_forge.models import VaultData, Category, Preset
from prompt_forge.lib import PromptForgeLib

@pytest.fixture
def empty_vault():
    return VaultData()

@pytest.fixture
def lib(empty_vault):
    return PromptForgeLib(empty_vault)

def test_add_category(lib):
    cat = lib.add_category("Subjects")
    assert len(lib.vault.categories) == 1
    assert cat.name == "Subjects"

def test_add_entry(lib):
    cat = lib.add_category("Subjects")
    entry = lib.add_entry(cat.id, "A majestic lion")
    assert len(cat.entries) == 1
    assert entry.text == "A majestic lion"

def test_generate_simple(lib):
    cat = lib.add_category("Subjects")
    lib.add_entry(cat.id, "Man")
    
    result = lib.generate_prompt()
    assert "Man" in result["prompt"]

def test_generate_with_preset(lib):
    cat1 = lib.add_category("Subject")
    lib.add_entry(cat1.id, "Hero")
    
    cat2 = lib.add_category("Style")
    lib.add_entry(cat2.id, "Oil Painting")
    
    # Preset that only enables Subject
    preset = Preset(name="Test Preset", 
                    base_prompt="Base", 
                    category_settings={cat1.id: True, cat2.id: False})
    
    result = lib.generate_prompt(preset)
    assert "Base" in result["prompt"]
    assert "Hero" in result["prompt"]
    # Style should be ignored?
    # Wait, my logic in lib.py:
    # "is_enabled_in_preset = preset.category_settings.get(cat.id, True)"
    # If I set it to False, it should be False.
    assert "Oil Painting" not in result["prompt"]
