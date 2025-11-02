import os
import cv2
from PIL import Image
import imagehash
from rembg import remove
import shutil

# --- CONFIGURATION ---
# This is the only line you might ever need to change.
# I have set it to the path you provided.
SOURCE_FOLDER = '/Users/nabeel/Downloads/Indian_bovine_breeds/Krishna_valley'
# You can adjust this threshold. Higher value = less sensitive to blur.
BLUR_THRESHOLD = 100.0 

# --- SCRIPT LOGIC (No changes needed below) ---

def find_and_move_duplicates(folder_path):
    hashes = {}
    duplicates_folder = os.path.join(folder_path, '00_duplicates')
    os.makedirs(duplicates_folder, exist_ok=True)
    
    print(f"\n--- Step 1: Scanning for duplicate images in '{folder_path}' ---")
    
    duplicate_count = 0
    for filename in os.listdir(folder_path):
        image_path = os.path.join(folder_path, filename)
        if not os.path.isfile(image_path):
            continue
            
        try:
            with Image.open(image_path) as img:
                h = imagehash.phash(img)
                if h in hashes:
                    print(f"  - Duplicate found: '{filename}' is a duplicate of '{hashes[h]}'")
                    # Move the duplicate file
                    shutil.move(image_path, os.path.join(duplicates_folder, filename))
                    duplicate_count += 1
                else:
                    hashes[h] = filename
        except Exception as e:
            print(f"  - Could not process {filename}: {e}")
    
    print(f"--- Finished Step 1: Moved {duplicate_count} duplicate files to '{duplicates_folder}' ---")

def find_and_move_blurry_images(folder_path, threshold):
    blurry_folder = os.path.join(folder_path, '00_blurry')
    os.makedirs(blurry_folder, exist_ok=True)
    
    print(f"\n--- Step 2: Scanning for blurry images (Threshold: {threshold}) ---")

    blurry_count = 0
    for filename in os.listdir(folder_path):
        image_path = os.path.join(folder_path, filename)
        if not os.path.isfile(image_path):
            continue

        try:
            image = cv2.imread(image_path)
            if image is None:
                continue
            
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            variance = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            if variance < threshold:
                print(f"  - Blurry image detected: '{filename}' (Variance: {variance:.2f})")
                shutil.move(image_path, os.path.join(blurry_folder, filename))
                blurry_count += 1
        except Exception as e:
            print(f"  - Could not process {filename}: {e}")

    print(f"--- Finished Step 2: Moved {blurry_count} blurry files to '{blurry_folder}' ---")


def remove_backgrounds_from_clean_images(source_folder):
    output_folder = os.path.join(source_folder, '01_final_dataset_no_bg')
    os.makedirs(output_folder, exist_ok=True)
    
    print(f"\n--- Step 3: Removing backgrounds from remaining images ---")
    
    processed_count = 0
    for filename in os.listdir(source_folder):
        source_path = os.path.join(source_folder, filename)
        if not os.path.isfile(source_path):
            continue

        # Define the final output path, ensuring it's a PNG
        output_filename = os.path.splitext(filename)[0] + '.png'
        output_path = os.path.join(output_folder, output_filename)
        
        try:
            with open(source_path, 'rb') as i:
                with open(output_path, 'wb') as o:
                    input_data = i.read()
                    output_data = remove(input_data)
                    o.write(output_data)
            print(f"  - Processed: '{filename}' -> '{output_filename}'")
            processed_count += 1
        except Exception as e:
            print(f"  - Could not remove background for {filename}: {e}")
            
    print(f"--- Finished Step 3: Created {processed_count} background-free images in '{output_folder}' ---")


if __name__ == "__main__":
    print("Starting Image Cleaning Pipeline...")
    print(f"Source Directory: {SOURCE_FOLDER}")
    
    # Run Step 1: Duplicates
    find_and_move_duplicates(SOURCE_FOLDER)
    
    # Run Step 2: Blurry Images
    find_and_move_blurry_images(SOURCE_FOLDER, BLUR_THRESHOLD)
    
    # Run Step 3: Background Removal
    remove_backgrounds_from_clean_images(SOURCE_FOLDER)
    
    print("\n\nPipeline Finished! Check the subfolders in your source directory.")