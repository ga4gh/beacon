"""Regression checks for the seven Beacon schemas used by the website."""
import json
import posixpath
import re
import unittest

import beacon_schema_docs as docs


class SchemaDocsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = docs.load_documents(docs.CACHE)
        cls.pages = docs.generate(cls.sources)

    def test_collection_fields_required_flags_and_examples(self):
        model = docs.ROOT / docs.MODEL
        roots = sorted(model.glob("*/defaultSchema.json"))
        self.assertEqual([p.parent.name for p in roots], list(docs.COLLECTIONS))
        for path in roots:
            with self.subTest(collection=path.parent.name):
                schema = json.loads(path.read_bytes())
                page = self.pages[path.parent.name + "_defaultSchema.md"]
                rows = re.findall(r"^\| \[([^]]+)\]([^|]+)\|", page, re.M)
                self.assertCountEqual([name for name, _ in rows], schema["properties"])
                required = sorted(schema.get("required", []), key=str.casefold)
                self.assertEqual([name for name, cell in rows if "schema-required" in cell], required)
                self.assertEqual([name for name, _ in rows[:len(required)]], required)
                for example in (path.parent / "examples").glob("*.json"):
                    self.assertIn(f'=== "{example.stem.removesuffix("-example")}"', page)
                    self.assertIn(f"/examples/{example.name})", page)

    def test_shared_id_keeps_each_parent_description(self):
        for name in ("analyses", "biosamples", "runs"):
            path = docs.ROOT / docs.MODEL / name / "defaultSchema.json"
            expected = json.loads(path.read_bytes())["properties"]["id"]["description"]
            section = self.pages["obj/id.md"].split(f"#in-{name}_defaultschema }}")[1]
            self.assertIn(expected.strip(), section.split("\n## ")[0])

    def test_variation_includes_all_four_alternatives_and_both_vrs_versions(self):
        page = self.pages["genomicVariations_defaultSchema.md"]
        for name in ("Variation (VRS 2)", "MolecularVariation (VRS 1.3)",
                     "SystemicVariation (VRS 1.3)", "LegacyVariation"):
            self.assertIn(f"[{name}]", page)
        self.assertIn("Allele (VRS 2)", self.pages["types/Variation-VRS-2.md"])
        self.assertIn("Allele (VRS 1.3)", self.pages["obj/MolecularVariation.md"])

    def test_deep_and_recursive_references(self):
        self.assertIn("[iso8601duration]", self.pages["obj/Age.md"])
        duo = self.pages["types/DUODataUse.md"]
        self.assertIn("[Ontology Term]", duo)
        for name in ("id", "version"):
            self.assertIn(f'#field-{name} }} <span class="schema-required">Required</span>', duo)
        self.assertIn("[Extension (GKM)](Extension-GKM.md)", self.pages["types/Extension-GKM.md"])

    def test_directory_lists_each_term_once_with_parents(self):
        index = self.pages["beacon_terms.md"]
        terms = [path for path in self.pages if "/" in path
                 and path not in ("obj/measures.md", "obj/CopyNumber.md")]
        self.assertCountEqual(re.findall(r"^\| \[[^]]+\]\(([^)]+)\)", index, re.M), terms)
        self.assertNotRegex(index, r"(?m)^\| .+ \|  \|$")
        self.assertIn("[Runs](runs_defaultSchema.md#field-id)", index)

    def test_nested_fields_link_down_and_back_to_the_correct_row(self):
        variation = self.pages["genomicVariations_defaultSchema.md"]
        self.assertIn("[biosampleId](obj/biosampleId.md#in-types-caselevelvariant)", variation)
        field = self.pages["obj/biosampleId.md"]
        self.assertIn("[CaseLevelVariant](../types/CaseLevelVariant.md#field-biosampleId)", field)
        parent = self.pages["types/CaseLevelVariant.md"]
        self.assertIn("(../genomicVariations_defaultSchema.md#field-caseLevelData)", parent)

    def test_requirements_are_scoped_to_the_parent_or_array_item(self):
        page = self.pages["genomicVariations_defaultSchema.md"]
        rows = {line.split("]")[0][3:]: line for line in page.splitlines() if line.startswith("| [")}
        self.assertIn("All fields are optional", rows["molecularAttributes"])
        self.assertIn("All fields are optional.", self.pages["types/MolecularAttributes.md"])
        self.assertIn("Required in each item</strong> [biosampleId]", rows["caseLevelData"])
        self.assertNotIn("schema-required", rows["caseLevelData"])

    def test_inherited_properties_keep_their_named_context(self):
        for collection, name, kind in (("individuals", "Sex", "this object"),
                                       ("cohorts", "DataTypesArray", "each item")):
            with self.subTest(name=name):
                page = self.pages[collection + "_defaultSchema.md"]
                anchor = "#in-types-" + name.lower()
                self.assertIn(f"Required in {kind}</strong> [id](obj/id.md{anchor})", page)
                self.assertIn(f"[label](obj/label.md{anchor})", page)
                self.assertIn(f"../types/{name}.md#field-id", self.pages["obj/id.md"])
                self.assertIn('#field-id } <span class="schema-required">Required</span>',
                              self.pages[f"types/{name}.md"])
        self.assertNotIn("#field-id", self.pages["obj/sex.md"])

    def test_value_hints(self):
        self.assertIn('<summary>Format</summary>`"date"`', self.pages["runs_defaultSchema.md"])
        self.assertIn("Allowed values", self.pages["individuals_defaultSchema.md"])
        hints = docs.value_hints({"minItems": 0, "default": False})
        self.assertIn(("Min items", "`0`"), hints)
        self.assertIn(("Default", "`false`"), hints)

    def test_field_examples_keep_json_types_and_boundaries(self):
        self.assertEqual(docs.field_examples({"example": "a|`b"}), '``"a|`b"``')
        self.assertEqual(docs.field_examples({"example": ["a", "b"]}), '`["a", "b"]`')
        self.assertEqual(docs.field_examples({"examples": ["a", "b"]}), '`"a"` `"b"`')
        self.assertEqual(docs.field_examples({"examples": [False, 0, None]}), "`false` `0` `null`")
        self.assertEqual(docs.field_examples({"examples": [[]]}), "`[]`")
        self.assertEqual(docs.field_examples({"example": {}}), "`{}`")
        self.assertEqual(docs.field_examples({}), "")

    def test_examples_are_separate_from_nested_fields_and_constraints(self):
        page = self.pages["biosamples_defaultSchema.md"]
        row = next(line for line in page.splitlines() if line.startswith("| [biosampleStatus]"))
        _, _, description, examples = row.strip("| ").split(" | ")
        self.assertIn("[label](obj/label.md#in-types-ontology-term)", description)
        self.assertIn("nested fields", description)
        self.assertIn("EFO:0009654", examples)
        self.assertNotIn("nested fields", examples)
        self.assertNotIn("| Examples |", self.pages["types/VariantLevelData.md"])
        for collection in docs.COLLECTIONS:
            page = self.pages[collection + "_defaultSchema.md"]
            self.assertIn("| Field | Type | Description | Examples |", page)
            for line in page.splitlines():
                if line.startswith("| ["):
                    cells = line[2:-2].split(" | ")
                    self.assertEqual(len(cells), 4, line)
                    for cell in cells:
                        self.assertLessEqual(cell.count("<details"), 1, line)

    def test_broken_reference_stops_generation(self):
        sources = self.sources.copy()
        del sources[docs.VRS2 + "Variation"]
        with self.assertRaisesRegex(ValueError, "Cannot resolve .*Variation"):
            docs.generate(sources)

    def test_every_relative_link_and_context_anchor_exists(self):
        for name, body in self.pages.items():
            for href in re.findall(r"\]\(([^)]+\.md(?:#[^)]+)?)\)", body):
                if "://" in href:
                    continue
                path, _, anchor = href.partition("#")
                target = posixpath.normpath(posixpath.join(posixpath.dirname(name), path))
                self.assertTrue(target in self.pages, f"{name} links to missing {target}")
                if anchor:
                    self.assertIn("{ #" + anchor + " }", self.pages[target], name)

    def test_repeatable(self):
        self.assertTrue(docs.generate(self.sources) == self.pages)


if __name__ == "__main__":
    unittest.main()
