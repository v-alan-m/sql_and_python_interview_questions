import os
import json
import importlib.util

class ExerciseManager:
    def __init__(self, base_folder="exercises"):
        self.base_folder = base_folder
        self.category_options = {
            "Python (Core)": "python_core",
            "Pandas (Python)": "python",
            "SQL and Pandas": "sql_and_pandas",
            "Sorting Algorithms": "sorting_algorithms",
            "Real-World Scenarios": "real_world_scenarios",
            "DE Architecture & Formats (MCQ)": "de_architecture",
            "DE Python and SQL Engineering": "de_python_and_sql_engineering"
        }
        self.level_options = {
            "Entry Level": "entry_algos",
            "Mid Level": "mid_algos",
            "Senior Level": "senior_algos",
            "Data Engineering (DE) Level": "de_algos"
        }
        self.de_level_options = {
            "Entry Level": "entry_de",
            "Mid Level": "mid_de",
            "Senior Level": "senior_de"
        }
        self.sub_options = {
            "System": "python_system",
            "Coding": "python_coding"
        }
        self.exercises = self.load_exercises()

    def load_exercises(self):
        exercises = {}
        if not os.path.exists(self.base_folder):
            os.makedirs(self.base_folder)
            os.makedirs(os.path.join(self.base_folder, "python"))
            os.makedirs(os.path.join(self.base_folder, "sql_and_pandas"))
        
        for root, dirs, files in os.walk(self.base_folder):
            for filename in files:
                if filename.endswith(".py"):
                    path = os.path.join(root, filename)
                    relative_path = os.path.relpath(path, self.base_folder)
                    exercise_key = relative_path.replace(os.sep, " > ")[:-3]
                    
                    spec = importlib.util.spec_from_file_location(filename[:-3], path)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    exercises[exercise_key] = module.get_exercise()
        return exercises

    def get_filtered_exercises(self, folder_prefix):
        return {k: v for k, v in self.exercises.items() if k.startswith(folder_prefix)}

    def get_exercise_modes(self, key):
        ex = self.exercises[key]
        if key.startswith("python_core > ") or ex.get("render_mode") == "mcq":
            return ["MCQ"]
        return list(ex.get("allowed_modes", ["SQL", "Python"]))

    def get_exercise_tags(self, key):
        return list(self.exercises[key].get("tags", []))

    def get_exercise_levels(self, key):
        return list(self.exercises[key].get("levels", []))

    def get_all_tags(self):
        tags = set()
        for ex in self.exercises.values():
            tags.update(ex.get("tags", []))
        return sorted(tags)

    def _searchable_text(self, key):
        ex = self.exercises[key]
        chunks = [
            key.replace("_", " ").replace(" > ", " "),
            ex.get("title", ""),
            ex.get("subtitle", ""),
            ex.get("description", ""),
            " ".join(ex.get("tags", [])),
            " ".join(t.replace("-", " ") for t in ex.get("tags", [])),
            " ".join(ex.get("levels", [])),
        ]
        for stage in ex.get("interview_stages", []):
            chunks.append(stage.get("title", ""))
            chunks.append(stage.get("scenario", ""))
        return " ".join(str(c) for c in chunks if c).lower()

    def search_exercises(self, query="", tags=None, levels=None, modes=None, match_all_tags=False):
        """
        Filter exercises using structured metadata (tags, levels, modes) plus full-text fallback.
        Comma-separated query clauses act as OR groups (e.g. "left join, parquet, tdd");
        whitespace-separated terms inside each clause act as AND terms.
        """
        selected_tags = set(tags or [])
        selected_levels = {lvl.lower() for lvl in (levels or [])}
        selected_modes = set(modes or [])

        raw_query = (query or "").strip().lower()
        or_clauses = []
        if raw_query:
            for clause in raw_query.split(","):
                tokens = [tok for tok in clause.strip().split() if tok]
                if tokens:
                    or_clauses.append(tokens)

        matched = {}
        for key, ex in self.exercises.items():
            if selected_tags:
                ex_tags = set(ex.get("tags", []))
                if match_all_tags:
                    if not selected_tags.issubset(ex_tags):
                        continue
                else:
                    if ex_tags.isdisjoint(selected_tags):
                        continue

            if selected_levels:
                ex_levels = {lvl.lower() for lvl in ex.get("levels", [])}
                if ex_levels.isdisjoint(selected_levels):
                    continue

            if selected_modes:
                ex_modes = set(self.get_exercise_modes(key))
                if ex_modes.isdisjoint(selected_modes):
                    continue

            if or_clauses:
                haystack = self._searchable_text(key)
                if not any(all(tok in haystack for tok in tokens) for tokens in or_clauses):
                    continue

            matched[key] = ex

        return matched

    def build_catalog(self):
        """Return a deterministic metadata catalog of all loaded exercises."""
        display_category_map = {v: k for k, v in self.category_options.items()}
        sub_topic_map = {}
        for mapping in (self.sub_options, self.level_options, self.de_level_options):
            for k, v in mapping.items():
                sub_topic_map[v] = k

        catalog = {}
        for key in sorted(self.exercises.keys()):
            ex = self.exercises[key]
            parts = key.split(" > ")
            top_folder = parts[0]
            sub_folder = parts[1] if len(parts) > 2 else None
            catalog[key] = {
                "title": ex.get("title", parts[-1]),
                "category": display_category_map.get(top_folder, top_folder),
                "sub_topic": sub_topic_map.get(sub_folder, sub_folder) if sub_folder else None,
                "levels": self.get_exercise_levels(key),
                "tags": self.get_exercise_tags(key),
                "modes": self.get_exercise_modes(key),
                "stages": len(ex.get("interview_stages", [])),
                "has_companion_mcq": bool(ex.get("mcq_questions")) and self.get_exercise_modes(key) != ["MCQ"],
            }
        return catalog

    def write_catalog(self, output_path="exercise_catalog.json"):
        catalog = self.build_catalog()
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(catalog, f, indent=2)
        return catalog
