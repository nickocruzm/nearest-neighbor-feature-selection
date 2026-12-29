import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from Data import read_data
from Visualizer import visualize_nodes

SVG_NS = "{http://www.w3.org/2000/svg}"


class VisualizerTest(unittest.TestCase):
    def _points(self, path):
        root = ET.parse(path).getroot()
        return [element for element in root.iter(f"{SVG_NS}circle") if element.get("class") == "point"]

    def test_creates_svg_with_one_point_per_instance(self):
        data = [[1.0, 0.0, 0.0], [2.0, 1.0, 1.0], [1.0, 0.5, 0.25]]
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = os.path.join(tmp_dir, "nested", "plot.svg")
            result = visualize_nodes(data, 1, 2, output_path, title="Tiny")
            self.assertEqual(result, output_path)
            self.assertTrue(os.path.isfile(output_path))
            self.assertEqual(len(self._points(output_path)), 3)

    def test_axes_map_feature_values_to_plot_corners(self):
        data = [[1.0, 0.0, 10.0], [2.0, 2.0, 20.0]]
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = os.path.join(tmp_dir, "plot.svg")
            visualize_nodes(data, 1, 2, output_path)
            points = self._points(output_path)
            self.assertEqual(len(points), 2)
            first, second = points
            self.assertLess(float(first.get("cx")), float(second.get("cx")))
            self.assertGreater(float(first.get("cy")), float(second.get("cy")))
            for point in points:
                self.assertTrue(0 <= float(point.get("cx")) <= 920)
                self.assertTrue(0 <= float(point.get("cy")) <= 660)

    def test_legend_and_axis_labels_present(self):
        data = [[1.0, 0.0, 0.0], [2.0, 1.0, 1.0]]
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = os.path.join(tmp_dir, "plot.svg")
            visualize_nodes(data, 1, 2, output_path)
            root = ET.parse(output_path).getroot()
            text = " ".join(element.text or "" for element in root.iter(f"{SVG_NS}text"))
            self.assertIn("Class 1.0", text)
            self.assertIn("Class 2.0", text)
            self.assertIn("Feature 1", text)
            self.assertIn("Feature 2", text)

    def test_constant_feature_does_not_divide_by_zero(self):
        data = [[1.0, 5.0, 0.0], [2.0, 5.0, 1.0]]
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = os.path.join(tmp_dir, "plot.svg")
            visualize_nodes(data, 1, 2, output_path)
            with open(output_path, encoding="utf-8") as svg_file:
                svg = svg_file.read()
            self.assertNotIn("nan", svg)
            self.assertEqual(len(self._points(output_path)), 2)

    def test_invalid_feature_number_raises(self):
        data = [[1.0, 0.0, 0.0], [2.0, 1.0, 1.0]]
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = os.path.join(tmp_dir, "plot.svg")
            with self.assertRaises(ValueError):
                visualize_nodes(data, 3, 1, output_path)
            with self.assertRaises(ValueError):
                visualize_nodes(data, 1, 0, output_path)
            self.assertFalse(os.path.exists(output_path))

    def test_small_dataset_renders_all_instances(self):
        dataset = os.path.join(ROOT, "datasets", "Small_dataset.txt")
        data = read_data(dataset)
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = os.path.join(tmp_dir, "small.svg")
            visualize_nodes(data, 5, 3, output_path)
            self.assertEqual(len(self._points(output_path)), 100)


if __name__ == "__main__":
    unittest.main()
