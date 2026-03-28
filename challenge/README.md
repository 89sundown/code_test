## Background

At Validin, we collect many data sources useful for threat intelligence gathering, including [DNS](https://docs.validin.com/docs/dns-data), [certificates](https://docs.validin.com/docs/certificate-transparency), [host responses](https://docs.validin.com/docs/host-responses), [registration](https://docs.validin.com/docs/registration-data) data, and references to [public reputation](https://docs.validin.com/docs/osint) data. For this challenge we'll be focusing specifically on our registration data. We collect this data from two sources: WHOIS and RDAP. Both are protocols to look up information about a domain or IP address, along with their ownership. We use both protocols to find registration information for all the domains we track.

RDAP data is available via public, unauthenticated RESTful HTTP APIs, often for both registries (e.g., Verisign) and registrars (e.g., Squarespace, GoDaddy). For example, to collect registration data for `validin.com` via RDAP from the registry and registrar, you'd visit these two URLs:

- `https://rdap.verisign.com/com/v1/domain/validin.com`
- `https://rdap.squarespace.domains/domain/validin.com`

While both of these URLs will use RDAP to fetch registration data, we'll get slightly different responses and information from each as the two entities collect and store different information about each domain registered.
## Assignment Overview

Validin built a system to collect RDAP responses from registries and registrars. However, the responses contain many fields that are not useful to threat hunters. Your assignment is to build an application that parses collected RDAP responses and emits a simpler, canonicalized object for each response.

Within the `~/challenge` directory you'll find multiple `.jsonl` files that contain raw RDAP response data from our collection systems. Using these files as a starting place, we want you to create a self contained application that can process a wide array of raw RDAP responses stored within `.jsonl` files. For each sample `.jsonl` file given, we've provided a corresponding `.expected.jsonl` file that represents the expected output from your application. 

For example, in the response from Verisign for [validin.com](http://validin.com) (which you can observe by visiting the URL above), name server entries look like this:  
  
```JSON
"nameservers": [
   {
    "objectClassName": "nameserver",
    "ldhName": "NS-CLOUD-A1.GOOGLEDOMAINS.COM"
   },
   {
    "objectClassName": "nameserver",
    "ldhName": "NS-CLOUD-A2.GOOGLEDOMAINS.COM"
   },
   {
    "objectClassName": "nameserver",
    "ldhName": "NS-CLOUD-A3.GOOGLEDOMAINS.COM"
   },
   {
    "objectClassName": "nameserver",
    "ldhName": "NS-CLOUD-A4.GOOGLEDOMAINS.COM"
   }
  ],
```
  
However, we'd like them to be emitted in the root object like this:

```JSON
"ns": [
  "ns-cloud-a1.googledomains.com",
  "ns-cloud-a2.googledomains.com",
  "ns-cloud-a3.googledomains.com",
  "ns-cloud-a4.googledomains.com"
 ],
```

For each root level field expected within the output JSON object, we've included a detailed description of the expected output per raw RDAP response. Please use this to guide your implementation. While the sample input and output files given are a good starting place, we recommend that you test your solution thoroughly to ensure that it is resilient.
## Output Format

Each output line must be a JSON object containing **only** the following keys:

* `found`
* `dom`
* `date`
* `src`
* `reg`
* `chng`
* `exp`
* `upd`
* `ns`
* `rel`
* `status`
* `sDNS`
* `roles`

Do not emit any additional keys.

## Output Key Definitions

### `found`

Boolean indicating whether the raw JSON object recieved from the RDAP request actually is an RDAP response.

Example:

```json
"found": true
```

### `dom`

The domain that the RDAP response is for.

Example:

```json
"dom": "example.com"
```

### `date`

The day when the RDAP request was made.

* Ensure this value is in the format `YYYY-MM-DD`

Example:

```json
"date": "1970-01-01"
```

### `src`

The full URL that produced the RDAP response.

Example output:

```json
"src": "https://your.rdap-endpoint.com/EXAMPLE.COM"
```

### `reg`

An array of registration event timestamps associated with the RDAP response.

Example output:

```json
"reg": [
  "1970-01-01T00:00:00Z"
]
```

### `chng`

An array of last changed event timestamps associated with the RDAP response.

Example output:

```json
"chng": [
  "1970-01-01T00:00:00Z"
]
```

### `exp`

An array of expiration-related event timestamps associated with the RDAP response.

Example output:

```json
"exp": [
  "1970-01-01T00:00:00Z"
]
```

### `upd`

An array of update timestamps associated with the RDAP database for the response.

Example output:

```json
"upd": [
  "1970-01-01T00:00:00Z"
]
```

### `ns`

An array of name server domains found within the RDAP response.

* Name server values must be emitted in lowercase

Example output:

```json
"ns": [
  "ns-cloud-a1.googledomains.com",
  "ns-cloud-a2.googledomains.com",
  "ns-cloud-a3.googledomains.com",
  "ns-cloud-a4.googledomains.com"
]
```

### `rel`

Related RDAP URLs associated with the response.

* if there are no `links` that are marked as `"related"` in the RDAP response, this key should not be present
* otherwise, this should be an array containing only URLs whose corresponding `rel` value is `"related"`

Example output:

```json
"rel": [
  "https://rdap.squarespace.domains/domain/EXAMPLE.COM"
]
```

### `status`

The status values associated with the RDAP response.

Example output:

```json
"status": [
  "client delete prohibited",
  "client transfer prohibited"
]
```

### `sDNS`

Boolean indicating whether the RDAP response shows the domain as delegation signed.

Example output:

```json
"sDNS": true
```

### `roles`

Contact information extracted from role-bearing entities in the RDAP response.

This should be emitted as an object where each key is a role and each value is an object containing the contact details associated with that role.

Example input:
```JSON
"entities": [
  {
   "objectClassName": "entity",
   "handle": "895",
   "roles": [
    "registrar"
   ],
   "links": [
    {
     "href": "http://domains2.squarespace.com",
     "type": "text/html",
     "value": "https://rdap.squarespace.domains/",
     "rel": "about"
    }
   ],
   "publicIds": [
    {
     "type": "IANA Registrar ID",
     "identifier": "895"
    }
   ],
   "vcardArray": [
    "vcard",
    [
     [
      "version",
      {},
      "text",
      "4.0"
     ],
     [
      "fn",
      {},
      "text",
      "Squarespace Domains II LLC"
     ]
    ]
   ],
   "entities": [
    {
     "objectClassName": "entity",
     "roles": [
      "abuse"
     ],
     "vcardArray": [
      "vcard",
      [
       [
        "version",
        {},
        "text",
        "4.0"
       ],
       [
        "fn",
        {},
        "text",
        ""
       ],
       [
        "tel",
        {
         "type": "voice"
        },
        "uri",
        "tel:+1.6466935324"
       ],
       [
        "email",
        {},
        "text",
        "abuse-complaints@squarespace.com"
       ]
      ]
     ]
    }
   ]
  }
 ]
```

Example output:
```json
"roles": {
  "abuse": {
    "tel": [
      "tel:+1.6466935324"
    ],
    "email": [
      "abuse-complaints@squarespace.com"
    ]
  }
}
```

## Example

### Example Input

```json
{"key":"liottaconsulting.com","type":"domain","link":"https://rdap.verisign.com/com/v1/domain/liottaconsulting.com","response":"HTTP/1.1 200 OK","status":200,"date":"20260324T175046Z","rdap":{"objectClassName":"domain","handle":"1873555856_DOMAIN_COM-VRSN","ldhName":"LIOTTACONSULTING.COM","links":[{"value":"https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM","rel":"self","href":"https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM","type":"application/rdap+json"},{"value":"https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM","rel":"related","href":"https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM","type":"application/rdap+json"}],"status":["client delete prohibited","client transfer prohibited"],"entities":[{"objectClassName":"entity","handle":"895","roles":["registrar"],"links":[{"href":"http://domains2.squarespace.com","type":"text/html","value":"https://rdap.squarespace.domains/","rel":"about"}],"publicIds":[{"type":"IANA Registrar ID","identifier":"895"}],"vcardArray":["vcard",[["version",{},"text","4.0"],["fn",{},"text","Squarespace Domains II LLC"]]],"entities":[{"objectClassName":"entity","roles":["abuse"],"vcardArray":["vcard",[["version",{},"text","4.0"],["fn",{},"text",""],["tel",{"type":"voice"},"uri","tel:+1.6466935324"],["email",{},"text","abuse-complaints@squarespace.com"]]]}]}],"events":[{"eventAction":"registration","eventDate":"2014-08-31T17:44:10Z"},{"eventAction":"expiration","eventDate":"2026-08-31T17:44:10Z"},{"eventAction":"last changed","eventDate":"2025-08-16T20:39:39Z"},{"eventAction":"last update of RDAP database","eventDate":"2026-03-24T17:50:38Z"}],"secureDNS":{"delegationSigned":true,"dsData":[{"keyTag":26006,"algorithm":8,"digestType":2,"digest":"8AAAD0E3FAAEFF38DCFE9C8ECB9194C9FFE9B421A767BB90093528B21B550154"}]},"nameservers":[{"objectClassName":"nameserver","ldhName":"NS-CLOUD-A1.GOOGLEDOMAINS.COM"},{"objectClassName":"nameserver","ldhName":"NS-CLOUD-A2.GOOGLEDOMAINS.COM"},{"objectClassName":"nameserver","ldhName":"NS-CLOUD-A3.GOOGLEDOMAINS.COM"},{"objectClassName":"nameserver","ldhName":"NS-CLOUD-A4.GOOGLEDOMAINS.COM"}],"rdapConformance":["rdap_level_0","icann_rdap_technical_implementation_guide_1","icann_rdap_response_profile_1"],"notices":[{"title":"Terms of Service","description":["Service subject to Terms of Use."],"links":[{"href":"https://www.verisign.com/domain-names/registration-data-access-protocol/terms-service/index.xhtml","type":"text/html","value":"https://rdap.verisign.com/com/v1/domain/liottaconsulting.com","rel":"terms-of-service"}]},{"title":"Status Codes","description":["For more information on domain status codes, please visit https://icann.org/epp"],"links":[{"href":"https://icann.org/epp","type":"text/html"}]},{"title":"RDDS Inaccuracy Complaint Form","description":["URL of the ICANN RDDS Inaccuracy Complaint Form: https://icann.org/wicf"],"links":[{"href":"https://icann.org/wicf","type":"text/html","value":"https://rdap.verisign.com/com/v1/domain/liottaconsulting.com","rel":"help"}]}]}}
```

### Example Output

```json
{"found":true,"dom":"liottaconsulting.com","date":"2026-03-24","src":"https://rdap.verisign.com/com/v1/domain/LIOTTACONSULTING.COM","reg":["2014-08-31T17:44:10Z"],"exp":["2026-08-31T17:44:10Z"],"chng":["2025-08-16T20:39:39Z"],"upd":["2026-03-24T17:50:38Z"],"ns":["ns-cloud-a1.googledomains.com","ns-cloud-a2.googledomains.com","ns-cloud-a3.googledomains.com","ns-cloud-a4.googledomains.com"],"rel":["https://rdap.squarespace.domains/domain/LIOTTACONSULTING.COM"],"status":["client delete prohibited","client transfer prohibited"],"sDNS":true,"roles":{"abuse":{"tel":["tel:+1.6466935324"],"email":["abuse-complaints@squarespace.com"]}}}
```

## Running Your Program

We will run your program like this:

```bash
cat <input file> | <your program>
````

Test files are available in this directory:

* `~/challenge/*.jsonl`

Expected output files are available in this directory:

* `~/challenge/*.expected.jsonl`

## Submission Instructions

In order to submit your solution, drop any and all files that you need to run your solution in your `~/submissions/` folder. Once, you've done this, we'll consider your solution submitted and we'll begin reviewing your submitted files. Please ensure whatever files that are in the submissions directory by **the deadline 11:59 PM EST on April 3rd** are your complete and working solution.

## Questions?

If you have further questions, please email `internships@validin.com`