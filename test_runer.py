import sys
import json
import subprocess
import glob
import os

def test_rdap_parser():
    # 1. Find all input files in the 'challenge' folder that end in .jsonl (but NOT .expected.jsonl)
    input_files = [f for f in glob.glob("challenge/*.jsonl") if not f.endswith(".expected.jsonl")]
    
    if not input_files:
        print("No input files found in the 'challenge' folder.")
        return

    all_passed = True

    for input_file in input_files:
        expected_file = input_file.replace(".jsonl", ".expected.jsonl")
        
        if not os.path.exists(expected_file):
            print(f"⚠️ Warning: Missing expected output file for {input_file}")
            continue
            
        print(f"\n--- Testing {input_file} ---")
        
        # 2. Run RDAP_parse.py as a subprocess, piping the input file into its standard input
        with open(input_file, 'r', encoding='utf-8') as f_in:
            result = subprocess.run(
                [sys.executable, "RDAP_parse.py"], 
                stdin=f_in, 
                capture_output=True, 
                text=True
            )
            
        # Check if the script crashed (threw a Python exception)
        if result.returncode != 0:
            print(f"❌ ERROR: Script crashed on {input_file}")
            print(result.stderr)
            all_passed = False
            continue

        # 3. Parse the outputs into a list of lines, skipping empty lines
        actual_lines = [line for line in result.stdout.split('\n') if line.strip()]
        
        with open(expected_file, 'r', encoding='utf-8') as f_exp:
            expected_lines = [line for line in f_exp.read().split('\n') if line.strip()]
            
        # Check if the program dropped or added lines
        if len(actual_lines) != len(expected_lines):
            print(f"❌ FAILED: Line count mismatch! Program output {len(actual_lines)} lines, but expected file has {len(expected_lines)} lines.")
            all_passed = False
            continue
            
        # 4. Compare the JSON objects line-by-line
        file_passed = True
        for i, (actual_str, expected_str) in enumerate(zip(actual_lines, expected_lines)):
            try:
                actual_json = json.loads(actual_str)
            except json.JSONDecodeError as e:
                print(f"❌ FAILED: Program output on line {i+1} is not valid JSON.\nError: {e}\nOutput: {actual_str}")
                file_passed = False
                break
                
            expected_json = json.loads(expected_str)
            
            # Compare the dictionaries mathematically!
            if actual_json != expected_json:
                print(f"❌ FAILED: Mismatch on line {i+1}!")
                
                # Find exactly which keys are different to help you debug
                for key in expected_json:
                    if expected_json.get(key) != actual_json.get(key):
                        print(f"  -> Key '{key}' differs:")
                        print(f"       Expected : {expected_json.get(key)}")
                        print(f"       Actual   : {actual_json.get(key)}")
                        
                for key in actual_json:
                    if key not in expected_json:
                        print(f"  -> Extra key in actual output: '{key}': {actual_json.get(key)}")
                        
                file_passed = False
                break
                
        if file_passed:
            print(f"✅ PASSED: All {len(actual_lines)} lines match perfectly!")
        else:
            all_passed = False

    if all_passed:
        print("\n🎉 ALL TESTS PASSED SUCCESSFULLY! 🎉")
    else:
        print("\n⚠️ SOME TESTS FAILED. See details above. ⚠️")

if __name__ == "__main__":
    test_rdap_parser()