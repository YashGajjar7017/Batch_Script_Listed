#!/usr/bin/env python3
"""
JSON Payload Checker and Transformer for IoT Parameters
Takes input JSON (list of parameter rows), validates all data, transforms to API payload format.
Usage: python check_json_payload.py input.json [vdinterval=5] [table=1] [--output payload.json]
"""

import json
import argparse
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ValidationResult:
    valid: bool
    errors: List[str]
    warnings: List[str]
    payload: Optional[Dict[str, Any]] = None
    stats: Dict[str, int] = None
    individual_payloads: List[Dict[str, Any]] = None

class JSONPayloadChecker:
    REQUIRED_KEYS = {"UUID Name", "requestID", "dataType", "Reg", "mf", "vd", "Alarm", "High", "Low"}
    # Optional: "SR No."
    
    NUMERIC_FIELDS = {"requestID", "dataType", "Reg", "mf", "vd", "High", "Low"}
    ALARM_VALUES = {"true", "false", "TRUE", "FALSE", True, False}
    
    @staticmethod
    def validate_and_transform(data: List[Dict[str, Any]], vdinterval: int = 5, table: int = 1) -> ValidationResult:
        """Validate JSON data and transform to API payload"""
        result = ValidationResult(valid=True, errors=[], warnings=[], stats={}, individual_payloads=[])
        
        # Check if list
        if not isinstance(data, list):
            result.valid = False
            result.errors.append("Root must be a list of parameter rows")
            return result
        
        if not data:
            result.valid = False
            result.errors.append("JSON data is empty")
            return result
        
        parameters = []
        tag_names = set()
        
        for i, row in enumerate(data):
            # Check required keys
            missing = JSONPayloadChecker.REQUIRED_KEYS - set(row.keys())
            if missing:
                result.errors.append(f"Row {i+1}: Missing keys: {missing}")
                result.valid = False
                continue
            
            # Validate numeric fields
            for field in JSONPayloadChecker.NUMERIC_FIELDS:
                val = row[field]
                try:
                    if isinstance(val, (int, float)):
                        row[field] = float(val)
                    else:
                        row[field] = float(str(val))
                except (ValueError, TypeError):
                    result.errors.append(f"Row {i+1}: '{field}' must be numeric: {val}")
                    result.valid = False
                    break
            
            # Validate Alarm
            alarm = row["Alarm"]
            if isinstance(alarm, str):
                row["Alarm"] = alarm.lower() in {"true", "TRUE"}
            elif isinstance(alarm, bool):
                pass
            else:
                result.warnings.append(f"Row {i+1}: Alarm '{alarm}' converted to bool")
                row["Alarm"] = bool(alarm)
            
            # Check tagName unique
            tag_name = row["UUID Name"]
            if tag_name in tag_names:
                result.warnings.append(f"Row {i+1}: Duplicate tagName '{tag_name}'")
            tag_names.add(tag_name)
            
            # Transform to param dict
            param = {
                "tagName": tag_name,
                "requestID": int(row["requestID"]),
                "dataType": int(row["dataType"]),
                "reg": int(row["Reg"]),
                "mf": float(row["mf"]),
                "vd": float(row["vd"]),
                "Alarm": row["Alarm"],
                "High": float(row["High"]),
                "Low": float(row["Low"])
            }
            parameters.append(param)
        
        if not result.valid:
            return result
        
        # Build full payload (all params)
        payload = {
            "status": "success",
            "vdinterval": vdinterval,
            "table": table,
            "parameters": parameters
        }
        
        # Build individual payloads for loop sending (1 param each)
        for param in parameters:
            individual_payload = {
                "status": "success",
                "vdinterval": vdinterval,
                "table": table,
                "parameters": [param]
            }
            result.individual_payloads.append(individual_payload)
        
        result.payload = payload
        result.stats = {
            "total_rows": len(data),
            "valid_rows": len(parameters),
            "unique_tags": len(tag_names)
        }
        
        print(f"✓ Validation passed: {result.stats['valid_rows']} valid parameters")
        if result.warnings:
            print("⚠ Warnings:")
            for w in result.warnings:
                print(f"  - {w}")
        
        return result
    
    @staticmethod
    def export_payload(payload: Dict[str, Any], output_path: str):
        """Export validated payload to JSON"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if not output_path:
            output_path = f"validated_payload_{timestamp}.json"
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(payload, f, indent=2)
        print(f"✓ Payload exported to: {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Check JSON data and build IoT API payload")
    parser.add_argument("input_json", help="Input JSON file path")
    parser.add_argument("--vdinterval", type=int, default=5, help="vdinterval (default: 5)")
    parser.add_argument("--table", type=int, default=3, help="table (default: 3)")
    parser.add_argument("--output", "-o", help="Output full payload JSON path")
    parser.add_argument("--individual-output", "-i", help="Output individual payloads JSONL")
    parser.add_argument("--batch-size", type=int, default=1, help="Params per batch (1 for loop every data)")
    args = parser.parse_args()
    
    # Load input JSON
    try:
        with open(args.input_json, "r") as f:
            data = json.load(f)
    except Exception as e:
        print(f"✗ Error loading {args.input_json}: {e}")
        sys.exit(1)
    
    # Validate and transform
    result = JSONPayloadChecker.validate_and_transform(data, args.vdinterval, args.table)
    
    if result.payload:
        JSONPayloadChecker.export_payload(result.payload, args.output)
        print("\nSample payload structure:")
        print(json.dumps(result.payload, indent=2)[:500] + "...")
    else:
        print("✗ Validation failed:")
        for error in result.errors:
            print(f"  - {error}")
        sys.exit(1)

if __name__ == "__main__":
    main()