### Notes on funtions

Recursively parses the JSON text and translates every nested string/object into its corresponding Python datatype.
https://docs.python.org/3/library/json.html#json.loads


### Test commands 

view the output of your main loop
`uv run pytest -s -k "test_view_output" test_json_parse.py`


### RFC9083 JSON Responses for RDAP
https://www.rfc-editor.org/rfc/rfc9083.html

The entity object class can contain the following members:
- objectClassName -- the string "entity"
- handle -- a string representing a registry-unique identifier of the entity
- vcardArray -- a jCard with the entity's contact information
- roles -- an array of strings, each signifying the relationship an object would have with its closest containing object (see Section 10.2.4 for a list of values)
- publicIds -- see Section 4.8
- entities -- an array of entity objects as defined by this section
- remarks -- see Section 4.3
- links -- see Section 4.2
- events -- see Section 4.5
- asEventActor -- this data structure takes the same form as the events data structure (see Section 4.5), but each object in the array MUST NOT have an "eventActor" member. These objects denote that the entity is an event actor for the given events. See Appendix B regarding the various ways events can be modeled.
- status -- see Section 4.6
- port43 -- see Section 4.7
- networks -- an array of IP network objects as defined in Section 5.4
- autnums -- an array of autnum objects as defined in Section 5.5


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


