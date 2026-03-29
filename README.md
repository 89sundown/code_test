### Notes on funtions

Recursively parses the JSON text and translates every nested string/object into its corresponding Python datatype.
https://docs.python.org/3/library/json.html#json.loads


### Test commands 

view the output of your main loop
`uv run pytest -s -k "test_view_output" test_json_parse.py`


### RFC9083 JSON Responses for RDAP
https://www.rfc-editor.org/rfc/rfc9083.html

- roles -- an array of strings, each signifying the relationship an object would have with its closest containing object (see Section 10.2.4 for a list of values)
- entities -- an array of entity objects as defined by this section


### RFC7095 jCard The JSON Format for vCard
https://datatracker.ietf.org/doc/html/rfc7095

```python

[
  "vcard",
  [
    # this is the properties array 
    ["version", {}, "text", "4.0"],
    ["fn", {}, "text", "John Doe"],
    ["gender", {}, "text", "M"],
    ["email", { "type": "work" }, "text", "john.doe@example.com"],
    ["categories", {}, "text", "computers", "cameras"]
  ]
]

### the template tel property

[ "property-name", { "parameter-key": "parameter-value" }, "type-identifier", "value"               ]
[ "tel",           { "type": "voice" },                    "uri",             "tel:+1.6466935324"   ]

### the email template property

[ "property-name", { "parameter-key": "parameter-value" }, "type-identifier", "value"                              ]
[ "email",         {},                                     "text",            "abuse-complaints@squarespace.com"   ]

```


