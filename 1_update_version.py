import re

def extract_version(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    version_number_pattern = r'@version\s+([\d\.]+)(?:-patch([\d\.]+))?'
    match = re.search(version_number_pattern, content)
    
    if match:
        current_version = match.group(1)
        patch_version = match.group(2)
        print(f"Current version found: {current_version}{'-patch' + patch_version if patch_version else 'None'}")
        
        if patch_version:
            patch_version = patch_version
        else:
            patch_version = "0.0.1"
        
        patch_parts = list(map(int, patch_version.split('.')))
        
        if patch_parts[2] < 9:
            patch_parts[2] += 1
        else:
            patch_parts[2] = 0
            if patch_parts[1] < 9:
                patch_parts[1] += 1
            else:
                patch_parts[1] = 0
                patch_parts[0] += 1
        
        new_patch_version = '.'.join(map(str, patch_parts))
        new_full_version = f'{current_version}-patch{new_patch_version}'
        
        print(f"New version will be: {new_full_version}")
        return new_full_version
    else:
        print("No version found.")
        return "96.5-patch0.0.1"  # fallback


def ensure_line_end(file_path, new_version):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()

            # Check the code ends with a line jump
            if not content.endswith('\n'):
                content += '\n'

            sub_pattern = r'@version\s+([\d\.]+)(?:-patch[\d\.]+)?'
            content = re.sub(sub_pattern, f'@version    {new_version}', content)

        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(content)

    except FileNotFoundError:
        print(f"File '{file_path}' not found.")
    except Exception as e:
        print(f"An error occurred: {e}")


def main():
    output_script_path = 'Bypass_All_Shortlinks.user.js'
    new_version = extract_version(output_script_path)
    ensure_line_end(output_script_path, new_version)

if __name__ == "__main__":
    main()
