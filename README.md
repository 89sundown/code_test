### Notes on funtions

Recursively parses the JSON text and translates every nested string/object into its corresponding Python datatype.
https://docs.python.org/3/library/json.html#json.loads


### test commands 

view the output of your main loop
`uv run pytest -s -k "test_view_output" test_json_parse.py`

### jCard - vcard format


```python
[
  "vcard",
  [
    [ "version", {}, "text", "4.0" ],
    [ "property-name", { "parameter-key": "parameter-value" }, "type-identifier", "value" ]
  ]
]

[
  "vcard",
  [
    ["version", {}, "text", "4.0"],
    ["fn", {}, "text", "John Doe"],
    ["gender", {}, "text", "M"],
    ["email", { "type": "work" }, "text", "john.doe@example.com"],
    ["categories", {}, "text", "computers", "cameras"]
  ]
]


```