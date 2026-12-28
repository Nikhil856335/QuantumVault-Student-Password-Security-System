from math import prod

from quantum_generator import quantum_random_bytes


def get_tap_positions(key):

    if len(key) != 32:
        raise ValueError("32-byte key required")

    k = list(key)

    x = (
        sum(k[0:6]) +
        prod(k[6:12]) % 9
    ) % 256

    y = (
        sum(k[6:11]) +
        prod(k[11:17]) % 19
    ) % 256

    z = (
        sum(k[11:16]) +
        prod(k[16:22]) % 83
    ) % 256

    w = (
        sum(k[16:21]) +
        prod(k[21:27]) % 57
    ) % 256

    return [x, y, z, w]


def generate_exam_token():

    # Generate 32-byte quantum-derived key
    key = quantum_random_bytes(32)

    # Initialize rotating wheel: 0 to 255
    wheel = list(range(256))

    # Generate quantum-derived shuffle values
    shuffle_values = quantum_random_bytes(255)

    # Shuffle wheel
    for i in range(255, 0, -1):

        j = shuffle_values[255 - i] % (i + 1)

        wheel[i], wheel[j] = (
            wheel[j],
            wheel[i]
        )

    # Calculate four sampling positions
    taps = get_tap_positions(key)

    # Dynamic wheel rotation
    rotation = 0

    random_values = quantum_random_bytes(64)

    token = bytearray()

    for i in range(32):

        rotation = (
            rotation + 1 + random_values[i] % 7
        ) % 256

        value = 0

        # Multi-tap sampling
        for tap in taps:

            position = (
                tap + rotation + i
            ) % 256

            value ^= wheel[position]

        value ^= random_values[i]

        token.append(value)

    # Return a 64-character hexadecimal token
    return token.hex().upper()