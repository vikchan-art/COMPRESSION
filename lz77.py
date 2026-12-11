import struct
import os

class LZ77:
    def __init__(self, window_size=4096, buffer_size=15):
        self.window_size = window_size
        self.buffer_size = buffer_size

    def find_longest_match(self, data, current_position):
        end_of_buffer = min(current_position + self.buffer_size, len(data))
        best_match_distance = -1
        best_match_length = -1
        start_index = max(0, current_position - self.window_size)
        
        for j in range(start_index, current_position):
            match_length = 0
            while (match_length < (end_of_buffer - current_position) and 
                   data[j + match_length] == data[current_position + match_length]):
                match_length += 1
            
            if match_length > best_match_length:
                best_match_distance = current_position - j
                best_match_length = match_length
                
        if best_match_length > 0:
            return (best_match_distance, best_match_length)
        return None

    def compress(self, input_filepath, output_filepath):
        with open(input_filepath, 'rb') as f:
            data = f.read()

        compressed_data = []
        i = 0
        while i < len(data):
            match = self.find_longest_match(data, i)
            if match:
                distance, length = match
                next_char = data[i + length] if i + length < len(data) else b''
                compressed_data.append((distance, length, next_char))
                i += length + 1
            else:
                next_char = data[i]
                compressed_data.append((0, 0, next_char))
                i += 1

        with open(output_filepath, 'wb') as f:
            for dist, length, char in compressed_data:
                f.write(struct.pack('>HB', dist, length))
                if isinstance(char, int):
                    f.write(bytes([char]))
                else:
                    f.write(char)

    def decompress(self, input_filepath, output_filepath):
        decompressed_data = bytearray()
        with open(input_filepath, 'rb') as f:
            while True:
                header = f.read(3)
                if not header or len(header) < 3:
                    break
                distance, length = struct.unpack('>HB', header)
                char_byte = f.read(1)
                if not char_byte:
                    break

                if length > 0:
                    start_idx = len(decompressed_data) - distance
                    for i in range(length):
                        decompressed_data.append(decompressed_data[start_idx + i])
                
                if char_byte != b'':
                    decompressed_data.extend(char_byte)

        with open(output_filepath, 'wb') as f:
            f.write(decompressed_data)
