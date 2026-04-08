from PIL import Image

# --- Функции для Задания 1.1 ---

def decode_from_blue(image_path, keys_path):
    try:
        img = Image.open(image_path)
        pixels = img.load()
        decoded_bytes = []

        with open(keys_path, 'r', encoding='utf-8') as f:
            for line in f:
                # Убирает переносы строк и лишние пробелы
                line = line.strip()
                # Пропускает пустые строки
                if not line:
                    continue
                
                line = line.replace('(', '').replace(')', '')
                parts = line.split(',') # 30, 10 -> [30, 10]
                if len(parts) != 2:
                    print(f"Предупреждение: Невозможно разобрать координаты в строке: '{line}'. Пропуск.")
                    continue
                
                try:
                    # строки в числа
                    x = int(parts[0].strip()) # strip() если пробел после запятой
                    y = int(parts[1].strip())
                    pixel = pixels[x, y]
                    blue_value = pixel[2] if len(pixel) >= 3 else 0
                    decoded_bytes.append(blue_value)
                    
                except (ValueError, IndexError) as e:
                    print(f"Предупреждение: Ошибка при обработке координат '{line}'. {e}. Пропуск.")
        
        if not decoded_bytes:
            print(f"Ошибка: В файле '{keys_path}' не найдены валидные координаты или изображение пустое.")
            return

        try:
            decoded_text = bytes(decoded_bytes).decode('utf-8') # байты в строку
            print(f"Задание 1.1: Декодирование из синего канала успешно выполнено!")
            print(f"Извлеченный текст: {decoded_text}")
            print(f"Полученные байты: {decoded_bytes}")
        except UnicodeDecodeError:
            print("Задание 1.1 выполнено с ошибкой декодирования UTF-8.")
            print(f"Полученные байты: {decoded_bytes}")

    except FileNotFoundError as e:
        print(f"Ошибка: Файл не найден. {e}")
    except Exception as e:
        print(f"Произошла непредвиденная ошибка: {e}")



# --- Функции для Задания 1.2 ---

def encode_b0_g(image_path, text):
    print(f"\nЗадания 1.2: Кодирование и декодирование методом b0-G")
    try:
        img = Image.open(image_path).convert('RGB')
        pixels = img.load()
        width, height = img.size

        # текст в байты + 0-байт - маркер конца
        text_bytes = text.encode('utf-8') + b'\x00'
        print(f"Исходный текст: '{text}'")
        print(f"Байты для кодирования (включая маркер конца): {list(text_bytes)}")
        
        # байты в биты
        bits = ''.join(format(byte, '08b') for byte in text_bytes)
        total_pixels = width * height
        total_bits = len(bits)
        
        if total_bits > total_pixels:
            print(f"Ошибка: Текст слишком длинный! Требуется {total_bits} пикселей, а в изображении их всего {total_pixels}.")
            return

        # Сохраняем исходные значения для вывода
        original_pixels = []
        bit_index = 0
        for y in range(height):
            for x in range(width):
                if bit_index >= total_bits:
                    break
                    
                r, g, b = pixels[x, y]
                original_pixels.append((x, y, r, g, b))
                current_bit = int(bits[bit_index])
                
                # Очищистка младшего бита + новый
                new_g = (g & ~1) | current_bit
                pixels[x, y] = (r, new_g, b)
                
                bit_index += 1
            if bit_index >= total_bits:
                break

        encoded_image_path = "encoded_" + image_path
        img.save(encoded_image_path)
        
        print("Доказательство корректности:")
        first_char_bits = bits[:8]
        first_char_ascii = chr(int(first_char_bits, 2))
        print(f"Биты первого символа: {first_char_bits} -> Символ: '{first_char_ascii}'")
        
        print("\nИзмененные пиксели (показаны первые 8):")
        for i in range(min(8, len(original_pixels))):
            x, y, r_old, g_old, b_old = original_pixels[i]
            r, g_new, b = pixels[x, y] 
            print(f"Пиксель ({x}, {y}):")
            print(f"  Исходный : ({r_old}, {g_old}, {b_old})")
            print(f"  Измененный: ({r}, {g_new}, {b})")
            print(f"  Бит в зеленом канале: {g_new & 1}")
        
        print(f"\nИзображение успешно сохранено как '{encoded_image_path}'")
        print(f"Закодировано байт: {len(text_bytes)} (включая маркер конца)")
        print(f"Закодировано бит: {total_bits}")
        return encoded_image_path
        
    except Exception as e:
        print(f"Произошла ошибка при кодировании: {e}")
        return None
    

def decode_b0_g(image_path):
    try:
        img = Image.open(image_path)
        
        if img.mode != 'RGB':
            img = img.convert('RGB')
            
        pixels = img.load()
        width, height = img.size

        extracted_bits = []
        decoded_bytes = bytearray()
        
        for y in range(height):
            for x in range(width):
                r, g, b = pixels[x, y]
                #младший бит зеленого канала
                extracted_bits.append(str(g & 1))
                
                # Если 8 бит - в байт
                if len(extracted_bits) == 8:
                    byte_str = ''.join(extracted_bits)
                    byte_value = int(byte_str, 2)
                    
                    if byte_value == 0:
                        print(f"Обнаружен маркер конца на байте {len(decoded_bytes)}")
                        break
                    
                    decoded_bytes.append(byte_value)
                    extracted_bits = [] 
   
            if len(extracted_bits) != 8 and extracted_bits:
                break
        
        try:
            decoded_text = decoded_bytes.decode('utf-8')   
            print("\n--- Результат декодирования (Задание 1.2) ---")
            print(f"Извлеченные байты (первые 12): {list(decoded_bytes[:20])}")
            print(f"Извлеченный текст: '{decoded_text}'")            
            return decoded_text
            
        except UnicodeDecodeError as e:
            print("\n--- Результат декодирования (Задание 1.2) ---")
            print(f"Ошибка декодирования UTF-8: {e}")
            print(f"Извлеченные байты: {list(decoded_bytes)}")
            
            try:
                ascii_text = decoded_bytes.decode('ascii')
                print(f"Текст в ASCII: {ascii_text}")
            except:
                pass
            
            return None
            
    except Exception as e:
        print(f"Произошла ошибка при декодировании: {e}")
        return None
    


def main():
    image_for_task_1_1 = "new2.png"  
    keys_for_task_1_1 = "key.txt"      

    image_for_task_1_2 = "new2.png"     
    message_to_hide = "Привет"     

    decode_from_blue(image_for_task_1_1, keys_for_task_1_1)
        
    encode_b0_g(image_for_task_1_2, message_to_hide)
    encoded_image_path = "encoded_" + image_for_task_1_2
    decode_b0_g(encoded_image_path)

if __name__ == "__main__":
    main()