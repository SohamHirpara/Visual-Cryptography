import os  # This helps work with folders and file paths.
import secrets  # This gives random choices suitable for security.
from PIL import Image  # This opens images and reads or changes their pixels.


# Each list gives one small pixel for share1, share2, share3 and share4.
# 0 means black and 255 means white.

white_patterns = [  # These patterns have an even number of black pixels.
    [255, 255, 255, 255],  # All four shares get a white pixel.
    [255, 255, 0, 0],  # Shares 3 and 4 get a black pixel.
    [255, 0, 255, 0],  # Shares 2 and 4 get a black pixel.
    [255, 0, 0, 255],  # Shares 2 and 3 get a black pixel.
    [0, 255, 255, 0],  # Shares 1 and 4 get a black pixel.
    [0, 255, 0, 255],  # Shares 1 and 3 get a black pixel.
    [0, 0, 255, 255],  # Shares 1 and 2 get a black pixel.
    [0, 0, 0, 0],  # All four shares get a black pixel.
]

black_patterns = [  # These patterns have an odd number of black pixels.
    [0, 255, 255, 255],  # Only share1 gets a black pixel.
    [255, 0, 255, 255],  # Only share2 gets a black pixel.
    [255, 255, 0, 255],  # Only share3 gets a black pixel.
    [255, 255, 255, 0],  # Only share4 gets a black pixel.
    [255, 0, 0, 0],  # Only share1 gets a white pixel.
    [0, 255, 0, 0],  # Only share2 gets a white pixel.
    [0, 0, 255, 0],  # Only share3 gets a white pixel.
    [0, 0, 0, 255],  # Only share4 gets a white pixel.
]


def make_folder(name):  # This makes a new folder beside the Python file.
    script_folder = os.path.dirname(os.path.abspath(__file__))  # Find this file's folder.
    folder = os.path.join(script_folder, name + "_" + secrets.token_hex(4))  # Add a random ending.
    os.mkdir(folder)  # Make the new folder without replacing an old folder.
    return folder  # Return its full path.


def create_shares(image_path):  # This hides the given QR image inside four shares.
    if image_path.strip() == "":  # Check whether the image path is empty.
        raise ValueError("Please enter your QR image path.")  # Stop without generating anything.

    with Image.open(image_path) as image:  # Open the given image and close its file afterwards.
        if image.width * image.height > 1_000_000:  # Check the original image size.
            raise ValueError("Use a QR image with at most 1,000,000 pixels.")  # Ask for a smaller image.
        if getattr(image, "n_frames", 1) != 1:  # Check that this is a still image.
            raise ValueError("Use a single-frame QR image.")  # Reject an animated image.
        rgba = image.convert("RGBA")  # Read the colours and any transparent areas.
        white = Image.new("RGBA", image.size, "white")  # Make a white background.
        source = Image.alpha_composite(white, rgba).convert("L")  # Put the image on white and make it grayscale.

    width, height = source.size  # Store the original image dimensions.
    share1 = Image.new("L", (width * 4, height * 4), 255)  # Make the first expanded share.
    share2 = Image.new("L", (width * 4, height * 4), 255)  # Make the second expanded share.
    share3 = Image.new("L", (width * 4, height * 4), 255)  # Make the third expanded share.
    share4 = Image.new("L", (width * 4, height * 4), 255)  # Make the fourth expanded share.

    for y in range(height):  # Go through every row of the original image.
        for x in range(width):  # Go through every pixel in this row.
            pixel = source.getpixel((x, y))  # Read the brightness of this pixel.

            if pixel < 128:  # Treat a dark original pixel as black.
                available_patterns = black_patterns.copy() + black_patterns.copy()  # Use each black-pixel pattern twice.
            else:  # Treat a light original pixel as white.
                available_patterns = white_patterns.copy() + white_patterns.copy()  # Use each white-pixel pattern twice.

            # Eight patterns used twice give 16 positions for a square 4x4 block.
            for i in range(16):  # Fill all 16 positions of the block.
                pattern = secrets.choice(available_patterns)  # Randomly choose one remaining pattern.
                available_patterns.remove(pattern)  # Remove this copy so each pattern is used only twice.
                new_x = 4 * x + i % 4  # Find the column inside this block.
                new_y = 4 * y + i // 4  # Find the row inside this block.

                share1.putpixel((new_x, new_y), pattern[0])  # Write the first value in share1.
                share2.putpixel((new_x, new_y), pattern[1])  # Write the second value in share2.
                share3.putpixel((new_x, new_y), pattern[2])  # Write the third value in share3.
                share4.putpixel((new_x, new_y), pattern[3])  # Write the fourth value in share4.

    folder = make_folder("four_shares")  # Make a new folder for these four shares.
    share1.save(os.path.join(folder, "share1.png"))  # Save the first share.
    share2.save(os.path.join(folder, "share2.png"))  # Save the second share.
    share3.save(os.path.join(folder, "share3.png"))  # Save the third share.
    share4.save(os.path.join(folder, "share4.png"))  # Save the fourth share.
    print("Four shares saved in:", folder)  # Show the location of the files.
    print("Keep the four shares with different holders.")  # Explain how to keep the QR hidden.
    return folder  # Return the output folder path.


def read_share(path):  # This opens a share without changing its pixels.
    with Image.open(path) as image:  # Open the file and close it after reading.
        if image.format != "PNG" or image.mode != "L" or getattr(image, "n_frames", 1) != 1:  # Check the saved image format.
            raise ValueError("Use the original grayscale PNG share.")  # Reject a converted or animated file.
        if image.width * image.height > 16_000_000:  # A share has 16 times the original pixel count.
            raise ValueError("This share is too large.")  # Stop before loading an oversized share.
        if "transparency" in image.info:  # The original shares do not have added transparency.
            raise ValueError("Use the original share without added transparency.")  # Reject added transparency.
        return image.copy()  # Keep the pixels after the file is closed.


def combine_shares(path1, path2, path3, path4):  # This combines all four shares into a clear QR image.
    share1 = read_share(path1)  # Open the first share.
    share2 = read_share(path2)  # Open the second share.
    share3 = read_share(path3)  # Open the third share.
    share4 = read_share(path4)  # Open the fourth share.

    if not (share1.size == share2.size == share3.size == share4.size):  # Check that all dimensions match.
        raise ValueError("All four shares must have the same size.")  # Stop if the images cannot align.

    width, height = share1.size  # Read the expanded image dimensions.

    if width % 4 != 0 or height % 4 != 0:  # Check that complete 4x4 blocks can fit.
        raise ValueError("Share width and height must be multiples of 4.")  # Reject wrongly sized images.

    stacked = Image.new("L", (width, height), 255)  # Make the physical-style stacked image.
    recovered = Image.new("L", (width // 4, height // 4), 255)  # Make the result at the original size.
    white_block = sorted(white_patterns + white_patterns)  # Arrange the expected white-pixel patterns for checking.
    black_block = sorted(black_patterns + black_patterns)  # Arrange the expected black-pixel patterns for checking.

    for y in range(height // 4):  # Visit every row of original-pixel positions.
        for x in range(width // 4):  # Visit every original-pixel position.
            block = []  # Store the 16 patterns read from this block.

            for i in range(16):  # Read every position in the 4x4 block.
                new_x = 4 * x + i % 4  # Find the column inside this block.
                new_y = 4 * y + i // 4  # Find the row inside this block.
                value1 = share1.getpixel((new_x, new_y))  # Read share1's pixel.
                value2 = share2.getpixel((new_x, new_y))  # Read share2's pixel.
                value3 = share3.getpixel((new_x, new_y))  # Read share3's pixel.
                value4 = share4.getpixel((new_x, new_y))  # Read share4's pixel.
                block.append([value1, value2, value3, value4])  # Store the four values at this position.
                value = min(value1, value2, value3, value4)  # Black in any share makes the stacked position black.
                stacked.putpixel((new_x, new_y), value)  # Write the stacked pixel.

            block.sort()  # Put the read patterns in the same order as the checking lists.

            if block == white_block:  # A white original pixel gives 14 black and 2 white stacked positions.
                recovered.putpixel((x, y), 255)  # Restore a fully white pixel.
            elif block == black_block:  # A black original pixel gives 16 black stacked positions.
                recovered.putpixel((x, y), 0)  # Restore a fully black pixel.
            else:  # The patterns do not form a valid block.
                raise ValueError("Invalid block. Use all four original PNG shares from the same folder.")  # Stop for this detected error.

    folder = make_folder("recovered")  # Make the output folder after the basic checks pass.
    stacked.save(os.path.join(folder, "stacked.png"))  # Save the physical-style stack.
    recovered.save(os.path.join(folder, "recovered_qr.png"))  # Save the clean QR.
    print("Images saved in:", folder)  # Show where the results were saved.
    print("Open recovered_qr.png to scan the clean result.")  # Tell which output to scan.
    return folder  # Return the output folder path.


if __name__ == "__main__":  # Run the menu when this file is started directly.
    try:  # Show a short message for common input or file errors.
        print("1. Make four shares from a QR")  # Show the share-generation option.
        print("2. Combine four shares")  # Show the recovery option.
        choice = input("Enter 1 or 2: ").strip()  # Read the selected option.

        if choice == "1":  # Make shares from the user's existing QR.
            path = input("Paste your QR image path: ").strip().strip('"')  # Read the path and remove copied quotes.
            create_shares(path)  # Make shares only when an image path is given.
        elif choice == "2":  # Recover the QR using all four shares.
            path1 = input("Paste the first share path: ").strip().strip('"')  # Read the first path.
            path2 = input("Paste the second share path: ").strip().strip('"')  # Read the second path.
            path3 = input("Paste the third share path: ").strip().strip('"')  # Read the third path.
            path4 = input("Paste the fourth share path: ").strip().strip('"')  # Read the fourth path.
            combine_shares(path1, path2, path3, path4)  # Combine all four shares.
        else:  # Handle an invalid menu choice.
            print("Please run again and choose 1 or 2.")  # Ask for a valid option.

    except (OSError, ValueError, EOFError, Image.DecompressionBombError) as error:  # Catch common file and input problems.
        print("Error:", error)  # Show why the operation stopped.
