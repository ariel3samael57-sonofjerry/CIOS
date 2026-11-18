"""
Skynet Solidity ABI Importer

Imports solc ABI JSON and produces typed bindings for the Skynet language.
Uses only the Python standard library.
"""

import json
from typing import Any, Dict, List, Optional, Union


class ABIImportError(Exception):
    """Raised when ABI import fails."""
    pass


def _map_solidity_type_to_skynet(sol_type: str) -> str:
    """
    Map Solidity type to Skynet type.
    
    Args:
        sol_type: Solidity type string (e.g., 'uint256', 'address', 'string')
        
    Returns:
        Skynet type string
    """
    # Remove array suffixes for base type mapping
    base_type = sol_type
    if '[' in sol_type:
        base_type = sol_type.split('[')[0]
    
    type_map = {
        'uint': 'uint',
        'uint8': 'uint8',
        'uint16': 'uint16',
        'uint32': 'uint32',
        'uint64': 'uint64',
        'uint128': 'uint128',
        'uint256': 'uint256',
        'int': 'int',
        'int8': 'int8',
        'int16': 'int16',
        'int32': 'int32',
        'int64': 'int64',
        'int128': 'int128',
        'int256': 'int256',
        'bool': 'bool',
        'address': 'address',
        'string': 'string',
        'bytes': 'bytes',
        'bytes1': 'bytes1',
        'bytes2': 'bytes2',
        'bytes3': 'bytes3',
        'bytes4': 'bytes4',
        'bytes5': 'bytes5',
        'bytes6': 'bytes6',
        'bytes7': 'bytes7',
        'bytes8': 'bytes8',
        'bytes9': 'bytes9',
        'bytes10': 'bytes10',
        'bytes11': 'bytes11',
        'bytes12': 'bytes12',
        'bytes13': 'bytes13',
        'bytes14': 'bytes14',
        'bytes15': 'bytes15',
        'bytes16': 'bytes16',
        'bytes17': 'bytes17',
        'bytes18': 'bytes18',
        'bytes19': 'bytes19',
        'bytes20': 'bytes20',
        'bytes21': 'bytes21',
        'bytes22': 'bytes22',
        'bytes23': 'bytes23',
        'bytes24': 'bytes24',
        'bytes25': 'bytes25',
        'bytes26': 'bytes26',
        'bytes27': 'bytes27',
        'bytes28': 'bytes28',
        'bytes29': 'bytes29',
        'bytes30': 'bytes30',
        'bytes31': 'bytes31',
        'bytes32': 'bytes32',
    }
    
    if base_type not in type_map:
        raise ABIImportError(f"Unsupported Solidity type: {sol_type}")
    
    skynet_type = type_map[base_type]
    
    # Re-apply array suffixes
    if '[' in sol_type:
        array_part = sol_type[sol_type.index('['):]
        skynet_type += array_part
    
    return skynet_type


def import_abi(abi_json: Union[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    """
    Import a Solidity ABI JSON and produce typed bindings.
    
    Args:
        abi_json: ABI as JSON string or already-parsed list of ABI entries
        
    Returns:
        Dictionary with 'functions', 'events', and 'types' keys
        
    Raises:
        ABIImportError: If ABI is invalid or contains unsupported types
    """
    if isinstance(abi_json, str):
        try:
            abi = json.loads(abi_json)
        except json.JSONDecodeError as e:
            raise ABIImportError(f"Invalid JSON: {e}")
    else:
        abi = abi_json
    
    if not isinstance(abi, list):
        raise ABIImportError("ABI must be a JSON array")
    
    result = {
        'functions': [],
        'events': [],
        'types': {}
    }
    
    for entry in abi:
        if not isinstance(entry, dict):
            raise ABIImportError("Each ABI entry must be an object")
        
        entry_type = entry.get('type')
        
        if entry_type == 'function':
            name = entry.get('name')
            if not name:
                raise ABIImportError("Function entry missing 'name'")
            
            inputs = entry.get('inputs', [])
            outputs = entry.get('outputs', [])
            
            func_binding = {
                'name': name,
                'inputs': [
                    {
                        'name': inp.get('name', f'arg{i}'),
                        'type': _map_solidity_type_to_skynet(inp.get('type', ''))
                    }
                    for i, inp in enumerate(inputs)
                ],
                'outputs': [
                    {
                        'name': out.get('name', f'ret{i}'),
                        'type': _map_solidity_type_to_skynet(out.get('type', ''))
                    }
                    for i, out in enumerate(outputs)
                ],
                'constant': entry.get('constant', False),
                'payable': entry.get('payable', False)
            }
            result['functions'].append(func_binding)
        
        elif entry_type == 'event':
            name = entry.get('name')
            if not name:
                raise ABIImportError("Event entry missing 'name'")
            
            inputs = entry.get('inputs', [])
            
            event_binding = {
                'name': name,
                'inputs': [
                    {
                        'name': inp.get('name', f'arg{i}'),
                        'type': _map_solidity_type_to_skynet(inp.get('type', '')),
                        'indexed': inp.get('indexed', False)
                    }
                    for i, inp in enumerate(inputs)
                ]
            }
            result['events'].append(event_binding)
    
    return result
