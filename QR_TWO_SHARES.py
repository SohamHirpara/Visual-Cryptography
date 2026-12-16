import os  # This helps work with folders and file paths.
import secrets  # This gives fresh random choices suitable for security.
from PIL import Image  # This opens images and reads or changes their pixels.


patterns = [  # All six patterns have two black and two white pixels.
    [0, 0, 255, 255],  # The top two pixels are black.
    [0, 255, 0, 255],  # The left two pixels are black.
    [0, 255, 255, 0],  # The top-left and bottom-right pixels are black.
    [255, 0, 0, 255],  # The top-right and bottom-left pixels are black.
    [255, 0, 255, 0],  # The right two pixels are black.
    [255, 255, 0, 0],  # The bottom two pixels are black.
]


def make_folder(name):  # This makes a new folder beside the Python file.
    script_folder = os.path.dirname(os.path.abspath(__file__))  # Find this file's folder.
    folder = os.path.join(script_folder, name + "_" + secrets.token_hex(4))  # Add a random ending.
    os.mkdir(folder)  # Make the new folder without overwriting an existing folder.
    return folder  # Return its full path.


def create_shares(image_path):  # This hides the given QR image inside two shares.
    if image_path.strip() == "":  # Check whether no image path was given.
        raise ValueError("Please enter your QR image path.")  # Stop without generating anything.

    with Image.open(image_path) as image:  # Open the given image and close its file afterwards.
        if image.width * image.height > 1_000_000:  # Avoid processing a very large image.
            raise ValueError("Use a QR image with at most 1,000,000 pixels.")  # Ask for a smaller image.
        if getattr(image, "n_frames", 1) != 1:  # Check that this is a still image.
            raise ValueError("Use a single-frame QR image.")  # Reject an animated image.
        rgba = image.convert("RGBA")  # Read the colours and any transparent areas.
        white = Image.new("RGBA", image.size, "white")  # Make white behind transparent areas.
        source = Image.alpha_composite(white, rgba).convert("L")  # Put the image on white and make it grayscale.

    width, height = source.size  # Store the original image dimensions.
    share1 = Image.new("L", (width * 2, height * 2), 255)  # Make the first expanded share.
    share2 = Image.new("L", (width * 2, height * 2), 255)  # Make the second expanded share.

    for y in range(height):  # Go through every row of the original image.
        for x in range(width):  # Go through every pixel in the current row.
            pixel = source.getpixel((x, y))  # Read the brightness of this pixel.
            pattern = secrets.choice(patterns)  # Randomly choose one of the six patterns.

            for i in range(4):  # Write the four small pixels of the chosen block.
                new_x = 2 * x + i % 2  # Find the left or right position.
                new_y = 2 * y + i // 2  # Find the top or bottom position.
                value1 = pattern[i]  # Take this small pixel for the first share.

                if pixel < 128:  # Treat a dark original pixel as black.
                    value2 = 255 - value1  # Put the opposite colour in the second share.
                else:  # Treat a light original pixel as white.
                    value2 = value1  # Put the same colour in the second share.

                share1.putpixel((new_x, new_y), value1)  # Write this pixel in the first share.
                share2.putpixel((new_x, new_y), value2)  # Write this pixel in the second share.

    folder = make_folder("shares")  # Make a new folder for this pair.
    share1.save(os.path.join(folder, "share1.png"))  # Save the first share as a PNG.
    share2.save(os.path.join(folder, "share2.png"))  # Save the second share as a PNG.
    print("Two shares saved in:", folder)  # Show the location of both files.
    print("Keep the two shares with different holders.")  # Explain how to keep the QR hidden.
    return folder  # Return the output folder path.


def read_share(path):  # This opens a share without changing its pixels.
    with Image.open(path) as image:  # Open the file and close it after reading.
        if image.format != "PNG" or image.mode != "L" or getattr(image, "n_frames", 1) != 1:  # Check the saved image format.
            raise ValueError("Use the original grayscale PNG share.")  # Reject a converted or animated file.
        if image.width * image.height > 4_000_000:  # Check the maximum expanded image size.
            raise ValueError("This share is too large.")  # Stop before loading an oversized share.
        if "transparency" in image.info:  # The original shares do not have added transparency.
            raise ValueError("Use the original share without added transparency.")  # Reject altered transparency settings.
        return image.copy()  # Keep the pixels after the file is closed.


def combine_shares(path1, path2):  # This combines two shares into a clear QR image.
    share1 = read_share(path1)  # Open the first share.
    share2 = read_share(path2)  # Open the second share.

    if share1.size != share2.size:  # Check whether the dimensions match.
        raise ValueError("Both shares must have the same size.")  # Stop if the images cannot align.

    width, height = share1.size  # Read the expanded image dimensions.

    if width % 2 != 0 or height % 2 != 0:  # Check that complete 2x2 blocks can fit.
        raise ValueError("Share width and height must both be even.")  # Reject wrongly sized images.

    stacked = Image.new("L", (width, height), 255)  # Make the physical-style stacked image.
    recovered = Image.new("L", (width // 2, height // 2), 255)  # Make the result at the original size.

    for y in range(height // 2):  # Visit every row of original-pixel positions.
        for x in range(width // 2):  # Visit every original-pixel position.
            block1 = []  # Store the first share's four small pixels.
            block2 = []  # Store the second share's four small pixels.
            black_count = 0  # Count the black positions after stacking.

            for i in range(4):  # Read all four positions in this block.
                new_x = 2 * x + i % 2  # Find the left or right position.
                new_y = 2 * y + i // 2  # Find the top or bottom position.
                value1 = share1.getpixel((new_x, new_y))  # Read the first share's pixel.
                value2 = share2.getpixel((new_x, new_y))  # Read the second share's pixel.
                block1.append(value1)  # Add this pixel to the first block.
                block2.append(value2)  # Add this pixel to the second block.
                value = min(value1, value2)  # Black in either share makes the stacked position black.
                stacked.putpixel((new_x, new_y), value)  # Save this stacked pixel.

                if value == 0:  # Check whether this position is black.
                    black_count += 1  # Increase the black-pixel count.

            if block1 not in patterns or block2 not in patterns:  # Check the basic block structure.
                raise ValueError("Invalid block. Use the original PNG shares.")  # Reject a damaged block.

            if black_count == 2:  # Identical blocks give two black positions.
                recovered.putpixel((x, y), 255)  # Restore a fully white original pixel.
            elif black_count == 4:  # Opposite blocks give four black positions.
                recovered.putpixel((x, y), 0)  # Restore a fully black original pixel.
            else:  # Three black positions indicate an invalid combination.
                raise ValueError("These shares do not match, or pixels were changed.")  # Stop for this detected error.

    folder = make_folder("recovered")  # Make the folder after the basic checks pass.
    stacked.save(os.path.join(folder, "stacked.png"))  # Save the physical-style stack.
    recovered.save(os.path.join(folder, "recovered_qr.png"))  # Save the clean QR.
    print("Images saved in:", folder)  # Show where the results were saved.
    print("Open recovered_qr.png to scan the clean result.")  # Tell which output to scan.
    return folder  # Return the output folder path.


if __name__ == "__main__":  # Run the menu when this file is started directly.
    try:  # Show a short message for common input or file errors.
        print("1. Make two shares from a QR")  # Show the share-generation option.
        print("2. Combine two shares")  # Show the recovery option.
        choice = input("Enter 1 or 2: ").strip()  # Read the selected option.

        if choice == "1":  # Make shares from the user's existing QR.
            path = input("Paste your QR image path: ").strip().strip('"')  # Read the path and remove copied quotes.
            create_shares(path)  # Make shares only if a valid image path is given.
        elif choice == "2":  # Recover the QR from two shares.
            path1 = input("Paste the first share path: ").strip().strip('"')  # Read the first file path.
            path2 = input("Paste the second share path: ").strip().strip('"')  # Read the second file path.
            combine_shares(path1, path2)  # Combine the two shares.
        else:  # Handle an invalid menu choice.
            print("Please run again and choose 1 or 2.")  # Ask for a valid option.

    except (OSError, ValueError, EOFError, Image.DecompressionBombError) as error:  # Catch common file and input problems.
        print("Error:", error)  # Show the reason the operation stopped.