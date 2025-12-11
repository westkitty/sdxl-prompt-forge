import random
from typing import List, Dict, Optional
from .models import VaultData, Category, Entry, Preset, EnhancementProfile

class PromptForgeLib:
    def __init__(self, vault: VaultData):
        self.vault = vault

    # --- CRUD Operations ---
    def add_category(self, name: str, cat_type: str = "other") -> Category:
        cat = Category(name=name, type=cat_type)
        self.vault.categories.append(cat)
        return cat
    
    def get_category_by_name(self, name: str) -> Optional[Category]:
        for c in self.vault.categories:
            if c.name.lower() == name.lower():
                return c
        return None

    def add_entry(self, category_id: str, text: str, tags: List[str] = None):
        for cat in self.vault.categories:
            if cat.id == category_id:
                entry = Entry(text=text, tags=tags or [])
                cat.entries.append(entry)
                return entry
        raise ValueError("Category not found")

    # --- Generation Logic ---
    # --- Generation Logic ---
    def generate_prompt(self, 
                       preset: Optional[Preset] = None, 
                       mode: str = "all",
                       base_prompt_override: str = None,
                       required_tags: List[str] = None) -> Dict[str, str]:
        
        segments = []
        meta = {}
        
        # 1. Base Prompt & Templates
        current_base = base_prompt_override if base_prompt_override is not None else (preset.base_prompt if preset else "")
        
        # Resolve [Category] tags in base prompt
        resolved_base = self._resolve_templates(current_base, meta)
        if resolved_base:
            segments.append(resolved_base)

        # 2. Random Categories (Standard Flow)
        categories_to_process = []
        if preset:
            for cat in self.vault.categories:
                if not cat.enabled: continue
                if preset.category_settings.get(cat.id, True):
                     categories_to_process.append(cat)
        else:
             categories_to_process = [c for c in self.vault.categories if c.enabled]

        # Mode Filter
        categories_to_process = self._apply_mode_filter(categories_to_process, mode)
        categories_to_process.sort(key=lambda x: x.order)

        for cat in categories_to_process:
            if cat.name in meta: continue # Already picked via template
            
            selected_text = self._pick_weighted(cat, required_tags) # Pass tags here
            if selected_text:
                segments.append(selected_text)
                meta[cat.name] = selected_text

        # 3. LoRAs
        for lora in self.vault.loras:
            if lora.enabled and random.random() < 0.3: # Random chance for enabled LoRAs? Or always?
                # Let's assume enabled means "available for random pool". 
                # For now, let's just append enabled LoRAs with a probability.
                segments.append(f"<lora:{lora.name}:{lora.weight}>")
                if lora.trigger_word:
                    segments.append(lora.trigger_word)

        # 4. Enhancements
        if preset:
             for enh_id in preset.enhancement_ids:
                enh = next((e for e in self.vault.enhancements if e.id == enh_id), None)
                if enh:
                    if enh.suffix_prompt:
                        segments.append(enh.suffix_prompt)

        # 5. Advanced Syntax Resolution ({a|b}, __wildcard__)
        final_prompt_str = ", ".join(filter(None, segments))
        final_prompt_str = self._resolve_syntax(final_prompt_str)
        
        # Cleanup
        final_prompt_str = final_prompt_str.replace(" ,", ",").replace(",,", ",").strip().strip(",")

        # 6. Negatives
        neg_segments = []
        if preset and preset.negative_prompt:
            neg_segments.append(preset.negative_prompt)
        
        for neg in self.vault.negatives:
            if neg.enabled:
                neg_segments.append(neg.text)
        
        final_negative = ", ".join(neg_segments)

        return {
            "prompt": final_prompt_str,
            "negative_prompt": final_negative,
            "meta": meta
        }

    def generate_batch(self, count: int, preset: Optional[Preset] = None, required_tags: List[str] = None) -> List[Dict[str, str]]:

        unique_results = []
        attempts = 0
        max_attempts = count * 5
        
        while len(unique_results) < count and attempts < max_attempts:
            res = self.generate_prompt(preset, required_tags=required_tags)

            
            # Simple deduplication check
            is_duplicate = False
            for existing in unique_results:
                if existing['prompt'] == res['prompt']:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                # Add to history
                from .models import HistoryEntry
                hist = HistoryEntry(prompt=res['prompt'], negative_prompt=res['negative_prompt'], meta=res['meta'])
                self.vault.history.insert(0, hist)
                if len(self.vault.history) > 50: # Keep last 50
                    self.vault.history.pop()
                
                unique_results.append(res)
            
            attempts += 1
            
        return unique_results

    # --- Helpers ---
    
    def _pick_weighted(self, category: Category, required_tags: List[str] = None) -> Optional[str]:
        if not category.entries: return None
        
        # Filter enabled
        valid = [e for e in category.entries if e.enabled]
        
        # Filter tags if provided
        # Filter tags if provided
        if required_tags:
            # Entry must have ANY of the required tags.
            valid = [e for e in valid if any(t.lower() in [rt.lower() for rt in required_tags] for t in e.tags)]

        if not valid:
            return None

        # Weighted choice
        total_weight = sum(e.weight for e in valid)
        if total_weight == 0: return None # No weighted entries, or all weights are 0
        
        pick = random.uniform(0, total_weight)
        current = 0
        for entry in valid:
            current += entry.weight
            if current >= pick:
                return entry.text
        return valid[-1].text # Fallback in case of floating point inaccuracies, return last valid entry

    def _apply_mode_filter(self, categories: List[Category], mode: str) -> List[Category]:
        filtered = []
        for cat in categories:
            # Mode logic same as before, simplified
            if mode == 'male':
                if cat.type == CategoryType.MODE_SPECIFIC and "Epic" in cat.name: continue
            elif mode == 'epic':
                 if cat.type == CategoryType.MODE_SPECIFIC and "Intimacy" in cat.name: continue
            filtered.append(cat)
        return filtered

    def _resolve_templates(self, text: str, meta_accumulator: Dict) -> str:
        """Resolves [CategoryName] replacement."""
        import re
        
        def replace(match):
            cat_name = match.group(1)
            cat = self.get_category_by_name(cat_name)
            if cat:
                val = self._pick_weighted(cat)
                if val:
                    meta_accumulator[cat_name] = val
                    return val
            return match.group(0) # Keep if not found

        return re.sub(r'\[([^\]]+)\]', replace, text)

    def _resolve_syntax(self, text: str) -> str:
        """Resolves {a|b|c} and __wildcard__ (mapped)."""
        import re
        
        # 1. {a|b|c}
        def variant_replace(match):
            options = match.group(1).split('|')
            return random.choice(options)
        
        text = re.sub(r'\{([^\}]+)\}', variant_replace, text)
        
        # 2. __wildcard__ (using mapped wildcards or fuzzy match category)
        def wild_replace(match):
            wname = match.group(1).lower()
            # Try to find mapped category
            for cat in self.vault.categories:
                # Naive slug match
                slug = cat.name.lower().replace(" ", "_")
                if slug == wname:
                   return self._pick_weighted(cat) or ""
            return "" # remove if not found?
            
        text = re.sub(r'__([a-zA-Z0-9_]+)__', wild_replace, text)
        
        return text

    # --- CRUD Management ---
    def create_category(self, name: str) -> Category:
        cat = Category(name=name)
        self.vault.categories.append(cat)
        self.save_callback()
        return cat

    def delete_category(self, cat_id: str) -> bool:
        initial_len = len(self.vault.categories)
        self.vault.categories = [c for c in self.vault.categories if c.id != cat_id]
        if len(self.vault.categories) != initial_len:
            self.save_callback()
            return True
        return False

    def create_preset(self, name: str, mode: str, tags: List[str], batch_count: int) -> Preset:
        # Capture current category states
        cat_settings = {c.id: c.enabled for c in self.vault.categories}
        
        preset = Preset(
            name=name,
            mode=mode,
            tags=tags,
            batch_count=batch_count,
            category_settings=cat_settings
        )
        self.vault.presets.append(preset)
        self.save_callback()
        return preset

    def delete_preset(self, preset_id: str) -> bool:
        initial_len = len(self.vault.presets)
        self.vault.presets = [p for p in self.vault.presets if p.id != preset_id]
        if len(self.vault.presets) != initial_len:
            self.save_callback()
            return True
        return False

    # --- Wildcards & Datasets ---
    def export_wildcards(self, output_dir: str):
        """Exports enabled entries of each category to a text file in output_dir."""
        import os
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        for cat in self.vault.categories:
            if not cat.enabled: continue
            
            # Sanitize filename
            safe_name = "".join(c for c in cat.name if c.isalnum() or c in (' ', '_', '-')).strip().replace(' ', '_').lower()
            filename = f"{safe_name}.txt"
            path = os.path.join(output_dir, filename)
            
            with open(path, "w", encoding="utf-8") as f:
                for entry in cat.entries:
                    if entry.enabled:
                        f.write(entry.text + "\n")
                        
    def generate_dataset_captions(self, count: int, mode: str = "descriptive") -> List[str]:
        """
        Generates captions for training.
        mode: 'descriptive' (natural language) or 'tags' (comma separated)
        """
        captions = []
        for _ in range(count):
            res = self.generate_prompt(mode='all') # Use all categories for richness
            text = res['prompt']
            if mode == 'tags':
                # It's already mostly comma separated in generate_prompt
                pass
            else:
                # Making it more descriptive might require different logic or just removing commas?
                # For now, we assume the prompt format is acceptable.
                # Maybe remove tags?
                pass
            captions.append(text)
        return captions


