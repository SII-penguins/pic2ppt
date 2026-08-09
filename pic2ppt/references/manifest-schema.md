# Manifest and coordinate schema

## Page manifest

Use one JSON manifest per page:

```json
{
  "schema_version": 1,
  "page_id": "page_001",
  "source_file": "slide_001.png",
  "source_width_px": 1920,
  "source_height_px": 1080,
  "target_slide_width_in": 13.333333,
  "target_slide_height_in": 7.5,
  "mapping": {
    "mode": "contain",
    "scale_in_per_px": 0.006944444,
    "offset_x_in": 0,
    "offset_y_in": 0
  },
  "assets": [
    {
      "order": 1,
      "file": "001_background.png",
      "section": "global",
      "kind": "background",
      "x_px": 0,
      "y_px": 0,
      "width_px": 1920,
      "height_px": 1080,
      "x_rel": 0,
      "y_rel": 0,
      "width_rel": 1,
      "height_rel": 1,
      "x_in": 0,
      "y_in": 0,
      "width_in": 13.333333,
      "height_in": 7.5,
      "source_origin": "raster",
      "note": "Text-free page background."
    }
  ]
}
```

Required asset fields:

- `order`, unique positive integer;
- `file`, unique filename relative to the page directory;
- `section` and `kind`;
- `x_px`, `y_px`, `width_px`, `height_px`;
- normalized coordinates;
- restoration coordinates in inches;
- `source_origin`: `raster`, `native_pptx`, or `reconstructed`;
- `note` describing what is included and excluded.

When native PPTX content is used, add:

```json
{
  "reference_file": "reference.pptx",
  "reference_slide_index": 3,
  "reference_object_id": "shape-17"
}
```

## Coordinate CSV

Write one row per asset using the same order and fields. CSV is a convenience view; JSON is authoritative.

## Text inventory

Use:

```json
{
  "page_id": "page_001",
  "layout_text": [
    {
      "id": "title",
      "recognized": "Editable title",
      "corrected": "Editable title",
      "correction_reason": null,
      "bbox_px": [80, 30, 640, 90],
      "style": {
        "font_face": "Generic Sans",
        "font_size_pt": 24,
        "bold": true,
        "color": "1F4E79",
        "align": "left"
      }
    }
  ],
  "embedded_text": [
    {
      "asset_file": "023_complete_chart.png",
      "reason": "Axis labels and legend belong to the complete chart."
    }
  ]
}
```

Do not include private source paths in manifests; store paths relative to `project_root`.

