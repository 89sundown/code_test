### Notes on funtions

Recursively parses the JSON text and translates every nested string/object into its corresponding Python datatype.
https://docs.python.org/3/library/json.html#json.loads


### test commands 

view the output of your main loop
`uv run pytest -s -k "test_view_output" test_json_parse.py`

### questions 

Shuld the last .com be capitalized? 

   "rel":[
      "https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM",
      "https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM"
   ],