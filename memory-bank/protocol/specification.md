# MiniTel-Lite Protocol Implementation

## Protocol Overview

The MiniTel-Lite protocol is a TCP-based protocol designed for secure system override operations. It features:
- Binary frame format
- Base64 encoding for transport
- SHA-256 integrity validation
- Nonce-based sequence tracking
- Stateful command processing

## Frame Format

### Wire Format
```
┌──────────┬─────────────┐
│   LEN    │  DATA_B64   │
│ (2 bytes)│ (LEN bytes) │
└──────────┴─────────────┘
```

### Binary Frame (after Base64 decoding)
```
┌─────────┬──────────┬───────────┬──────────┐
│   CMD   │  NONCE   │  PAYLOAD  │   HASH   │
│(1 byte) │(4 bytes) │(0-65535 B)│(32 bytes)│
└─────────┴──────────┴───────────┴──────────┘
```

## Field Descriptions

### Length (LEN)
- Size: 2 bytes
- Encoding: Big-endian
- Purpose: Length of Base64-encoded data
- Range: 0-65535

### Command (CMD)
- Size: 1 byte
- Purpose: Identifies command type
- Values:
  - 0x01: HELLO
  - 0x02: DUMP
  - 0x04: STOP_CMD
  - 0x81: HELLO_ACK
  - 0x82: DUMP_FAILED
  - 0x83: DUMP_OK
  - 0x84: STOP_OK

### Nonce
- Size: 4 bytes
- Encoding: Big-endian
- Purpose: Sequence tracking
- Pattern: Increments by 1 each message

### Payload
- Size: Variable (0-65535 bytes)
- Encoding: UTF-8
- Purpose: Command-specific data
- Content: Depends on command type

### Hash
- Size: 32 bytes
- Algorithm: SHA-256
- Input: CMD + NONCE + PAYLOAD
- Purpose: Integrity validation

## Command Specifications

### HELLO (0x01)
- Direction: Client → Server
- Purpose: Initialize connection
- Payload: Empty
- Response: HELLO_ACK (0x81)
- State Effect: Sets initial nonce

### DUMP (0x02)
- Direction: Client → Server
- Purpose: Request memory dump
- Payload: Empty
- Response: DUMP_FAILED (0x82) or DUMP_OK (0x83)
- State Effect: Increments dump counter

### STOP_CMD (0x04)
- Direction: Client → Server
- Purpose: Clean shutdown
- Payload: Empty
- Response: STOP_OK (0x84)
- State Effect: Terminates session

## Encoding Process

### Frame Creation
1. Assemble binary frame components
   ```
   frame = CMD + NONCE + PAYLOAD
   ```

2. Calculate SHA-256 hash
   ```
   hash = SHA256(frame)
   ```

3. Append hash
   ```
   complete_frame = frame + hash
   ```

4. Base64 encode
   ```
   encoded = Base64(complete_frame)
   ```

5. Add length prefix
   ```
   final = len(encoded) + encoded
   ```

## Decoding Process

### Frame Processing
1. Read length prefix (2 bytes)
2. Read exact length of Base64 data
3. Base64 decode
4. Extract frame components
5. Validate hash
6. Process command

## State Management

### Nonce Tracking
- Client starts at 0
- Server responds with +1
- Each message increments by 1
- Validates sequence integrity

### Command State
- Tracks command sequence
- Maintains dump counter
- Manages session state
- Handles transitions

## Error Handling

### Protocol Violations
- Invalid nonce
- Unknown command
- Malformed frame
- Hash mismatch
- Invalid Base64

### Recovery Actions
- Immediate disconnect
- Log violation
- Report error
- Clean up resources

## Implementation Notes

### Security
- Validate all inputs
- Check buffer lengths
- Verify hashes
- Handle errors safely

### Performance
- Minimize allocations
- Efficient encoding
- Quick validation
- Smart buffering

### Reliability
- Verify sequences
- Handle timeouts
- Manage resources
- Clean disconnection

## Testing Requirements

### Protocol Tests
- Frame encoding/decoding
- Hash validation
- Nonce sequence
- Command handling

### Error Tests
- Invalid frames
- Bad sequences
- Protocol violations
- Recovery handling

### Integration Tests
- Full sequences
- State transitions
- Error recovery
- Clean shutdown
