"""Regression checks for editable objects, XML labels, and routing."""
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from diagram_builder import DiagramCanvas, build_demo_type_a_pipeline, build_demo_type_b_zoomin


class DiagramBuilderTests(unittest.TestCase):
    def test_drawio_preserves_labels_and_link_types(self):
        canvas = DiagramCanvas(400, 300)
        canvas.title_banner(10, 20, "材料 < A & B")
        canvas.dashed_container(10, 48, 380, 240, label="主幹", label_pos="left_vertical")
        canvas.node(45, 65, 110, 55, "參考資料", "第一行\n第二行", badge="KEY")
        canvas.trapezoid(200, 65, 100, 55, "轉換")
        canvas.op_circle(250, 160, symbol="Σ")
        canvas.ortho_arrow([(155, 90), (200, 90)], label="資料")
        canvas.zoom_callout((300, 70), (300, 115), (340, 65), (340, 130))
        canvas.legend_box(45, 190, 175, 75, [("op", "Σ", "加總")])

        drawio = ET.fromstring(canvas.render_drawio())
        cells = drawio.findall(".//mxCell")
        by_label = {cell.get("value"): cell for cell in cells}
        self.assertIn("材料 &lt; A &amp; B", by_label)
        self.assertIn("第一行<br>第二行", by_label)
        self.assertIn("rotation=-90", by_label["主幹"].get("style"))
        self.assertIn("shape=ellipse", by_label["Σ"].get("style"))
        self.assertIn("shape=trapezoid", by_label["轉換"].get("style"))
        self.assertIn("加總", by_label)
        self.assertIn("KEY", by_label)
        arrows = [cell.get("style") for cell in cells if cell.get("edge") == "1"]
        self.assertEqual(sum("endArrow=none" in style and "dashPattern=6 4" in style for style in arrows), 2)
        self.assertEqual(sum("endArrow=classic" in style for style in arrows), 1)
        svg = ET.fromstring(canvas.render_svg())
        self.assertIn("材料 < A & B", list(svg.itertext()))

    def test_invalid_geometry_is_rejected_before_emitting_objects(self):
        canvas = DiagramCanvas(100, 100)
        svg, drawio = canvas.render_svg(), canvas.render_drawio()
        with self.assertRaisesRegex(ValueError, "not orthogonal"):
            canvas.ortho_arrow([(10, 10), (20, 20)])
        with self.assertRaisesRegex(ValueError, "does not fit"):
            canvas.node(90, 0, 20, 20, "Out")
        self.assertEqual(canvas.render_svg(), svg)
        self.assertEqual(canvas.render_drawio(), drawio)

    def test_demos_reproduce_committed_examples(self):
        examples = Path(__file__).resolve().parents[1] / "examples"
        with tempfile.TemporaryDirectory() as folder:
            for builder, stem in (
                (build_demo_type_a_pipeline, "demo_pipeline_4step"),
                (build_demo_type_b_zoomin, "demo_zoomin_architecture"),
            ):
                for output in builder(Path(folder) / stem):
                    ET.parse(output)
                    self.assertEqual(output.read_bytes(), (examples / output.name).read_bytes())

    def test_save_rejects_overlapping_foreground_but_allows_container_and_edge_contact(self):
        canvas = DiagramCanvas(200, 120)
        canvas.dashed_container(6, 5, 188, 106)
        canvas.node(20, 20, 50, 45, "Input")
        canvas.node(105, 20, 60, 45, "Output")
        canvas.ortho_arrow([(70, 40), (105, 40)])
        canvas.validate_geometry()
        canvas.op_circle(68, 60, 9, "Σ")
        with tempfile.TemporaryDirectory() as folder:
            stem = Path(folder) / "overlap"
            with self.assertRaisesRegex(ValueError, "Input.*overlaps.*Σ"):
                canvas.save(stem)
            self.assertEqual(list(Path(folder).iterdir()), [])

    def test_routes_check_nodes_even_when_nodes_are_added_after_connectors(self):
        canvas = DiagramCanvas(150, 100)
        canvas.ortho_arrow([(12, 40), (140, 40)])
        canvas.node(40, 20, 40, 50, "Bystander")
        with self.assertRaisesRegex(ValueError, "crosses node 'Bystander'"):
            canvas.validate_geometry()

    def test_unreadable_node_label_is_rejected_with_its_actual_fill(self):
        canvas = DiagramCanvas(150, 100)
        canvas.pal["roles"]["backbone"]["fill"] = "#252A30"
        with self.assertRaisesRegex(ValueError, "Text contrast for 'Too dark'"):
            canvas.node(20, 20, 100, 50, "Too dark")


if __name__ == "__main__":
    unittest.main()
