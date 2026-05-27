from PIL import Image


# ============================================================
# ЧТЕНИЕ КООРДИНАТ (БЕЗ REGEX)
# ============================================================
def read_keys(filename):
    coords = []

    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:

                line = line.strip()

                # убираем скобки и запятые вручную
                line = line.replace("(", "")
                line = line.replace(")", "")
                line = line.replace(",", " ")

                parts = line.split()

                if len(parts) >= 2:
                    try:
                        x = int(parts[0])
                        y = int(parts[1])
                        coords.append((x, y))
                    except ValueError:
                        continue

    except FileNotFoundError:
        print("Ошибка: файл keys не найден.")
        return []

    return coords


# ============================================================
# ДЕКОДИРОВАНИЕ ИЗ BLUE КАНАЛА (1 пиксель = 1 байт)
# ============================================================
def decode_blue_channel(image_path, keys_path):
    coords = read_keys(keys_path)

    if not coords:
        print("Нет координат.")
        return ""

    try:
        img = Image.open(image_path).convert("RGB")
        pixels = img.load()
        width, height = img.size
    except Exception:
        print("Ошибка открытия изображения.")
        return ""

    result_bytes = []

    for x, y in coords:

        if 0 <= x < width and 0 <= y < height:
            r, g, b = pixels[x, y]
            result_bytes.append(b)

            # стоп-символ (если есть)
            if b == 0:
                break

    try:
        return bytes(result_bytes).decode("utf-8", errors="ignore")
    except Exception:
        return ""


# ============================================================
# LSB ФУНКЦИИ
# ============================================================
def get_bit(value):
    return value & 1


def set_bit(value, bit):
    return (value & 0xFE) | bit


def text_to_bits(text):
    bits = []
    for ch in text.encode("utf-8"):
        for i in range(8):
            bits.append((ch >> i) & 1)
    return bits


def bits_to_text(bits):
    chars = []

    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for j in range(8):
            byte |= (bits[i + j] << j)

        if byte == 0:
            break

        chars.append(byte)

    try:
        return bytes(chars).decode("utf-8", errors="ignore")
    except Exception:
        return ""


# ============================================================
# КОДИРОВАНИЕ (b0-R, b0-B)
# ============================================================
def encode_rb(image_path, output_path, keys_path, text):
    coords = read_keys(keys_path)

    if not coords:
        print("Нет координат.")
        return

    try:
        img = Image.open(image_path).convert("RGB")
        pixels = img.load()
        width, height = img.size
    except Exception:
        print("Ошибка открытия изображения.")
        return

    bits = text_to_bits(text + "\0")

    max_bits = len(coords) * 2

    if len(bits) > max_bits:
        print("Ошибка: текст слишком длинный.")
        return

    bit_index = 0

    for x, y in coords:

        if bit_index >= len(bits):
            break

        if 0 <= x < width and 0 <= y < height:

            r, g, b = pixels[x, y]

            if bit_index < len(bits):
                r = set_bit(r, bits[bit_index])
                bit_index += 1

            if bit_index < len(bits):
                b = set_bit(b, bits[bit_index])
                bit_index += 1

            pixels[x, y] = (r, g, b)

    img.save(output_path)
    print("Сохранено:", output_path)


# ============================================================
# ДЕКОДИРОВАНИЕ (b0-R, b0-B)
# ============================================================
def decode_rb(image_path, keys_path):
    coords = read_keys(keys_path)

    if not coords:
        print("Нет координат.")
        return ""

    try:
        img = Image.open(image_path).convert("RGB")
        pixels = img.load()
        width, height = img.size
    except Exception:
        print("Ошибка открытия изображения.")
        return ""

    bits = []

    for x, y in coords:

        if 0 <= x < width and 0 <= y < height:
            r, g, b = pixels[x, y]

            bits.append(get_bit(r))
            bits.append(get_bit(b))

    return bits_to_text(bits)


# ============================================================
# MAIN
# ============================================================
def main():

    print("\n1 - Декодирование BLUE")
    print("2 - Кодирование b0-R, b0-B")
    print("3 - Декодирование b0-R, b0-B")

    choice = input("\nВыбор: ")

    if choice == "1":
        img = input("image: ")
        key = input("keys: ")
        print(decode_blue_channel(img, key))

    elif choice == "2":
        img = input("image: ")
        out = input("output: ")
        key = input("keys: ")
        text = input("text: ")
        encode_rb(img, out, key, text)

    elif choice == "3":
        img = input("image: ")
        key = input("keys: ")
        print(decode_rb(img, key))

    input("\nEnter для выхода...")


if __name__ == "__main__":
    main()