import os, requests

def generate_metadata_file(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    start_index = None
    end_index = None

    for i, line in enumerate(lines):
        if line.startswith("// ==UserScript=="):
            start_index = i
        elif line.startswith("// ==/UserScript=="):
            end_index = i
            break

    if start_index is not None and end_index is not None:
        metadata_lines = lines[start_index:end_index + 1]
        with open(output_file, 'w', encoding='utf-8') as f:
            f.writelines(metadata_lines)
        print("Metadata extracted successfully!")
    else:
        print("Could not find metadata in the input file.")


def process_js_files(folder_path, target_file):

    with open(target_file, 'r', encoding='utf-8') as f:
        target_file_lines = f.readlines()

    grant_lines = []
    match_lines = []
    include_lines = []
    require_lines = []
    resource_lines = []
    after_user_script_lines = []

    for filename in sorted(os.listdir(folder_path)):
        if filename.endswith(".js"):
            with open(os.path.join(folder_path, filename), 'r', encoding='utf-8') as f:
                lines = f.readlines()

                for line in lines:
                    if "@match" in line or "@include" in line or "@resource" in line or "@require" in line or "@grant" in line:
                        if line.startswith("// @grant"):
                            grant_lines.append(line)
                        elif line.startswith("// @match"):
                            match_lines.append(line)
                        elif line.startswith("// @include"):
                            include_lines.append(line)
                        elif line.startswith("// @require"):
                            require_lines.append(line)
                        elif line.startswith("// @resource"):
                            require_lines.append(line)

# No need for this anymore. Since this is now a hardfork, extra bypasses will be added manually. Kept for reference.
#
#                after_user_script = False
#                for line in lines:
#                    if after_user_script:
#                        after_user_script_lines.append(line)
#                    elif "// ==/UserScript==" in line:
#                        after_user_script = True
#
#    with open(target_file, 'r+', encoding='utf-8') as f:
#        content = f.readlines()
#        exclude_index = next((i for i, line in enumerate(content) if "@exclude" in line), None)
#        if exclude_index is not None:
#            # Add match_lines and require_lines before the first @exclude line
#            content = content[:exclude_index] + grant_lines + match_lines + include_lines + require_lines + resource_lines  + content[exclude_index:]
#        # Add lines after "// ==/UserScript=="
#        content.extend(after_user_script_lines)
#        f.seek(0)
#         f.writelines(content)


    target_match_lines = []
    with open(target_file, 'r', encoding='utf-8') as f:
        for line in f:
            if "// @match" in line or "// @include" in line:
                target_match_lines.append(line.strip())

    def strip_rule(line):
        return line.strip()[len("// @match"):].strip() if line.strip().startswith("// @match") else line.strip()[len("// @include"):].strip()

    metadata_rules = [strip_rule(line) for line in target_match_lines if "recaptcha" not in line]
    match_rules = [strip_rule(line) for line in target_match_lines if line.strip().startswith("// @match") and "recaptcha" not in line]
    include_rules = [strip_rule(line) for line in target_match_lines if line.strip().startswith("// @include") and "recaptcha" not in line]

    for line in match_lines + include_lines:
        rule = line.strip()
        rule = rule[len("// @match"):].strip() if rule.startswith("// @match") else rule[len("// @include"):].strip()
        if rule in metadata_rules:
            if line.strip().startswith("// @match") and rule not in match_rules:
                match_rules.append(rule)
            elif line.strip().startswith("// @include") and rule not in include_rules:
                include_rules.append(rule)

    def write_lines(filename, lines):
        with open(filename, 'w', encoding='utf-8') as f:
            for line in lines:
                f.write(line + '\n')

    write_lines("match_rules.txt", match_rules)
    write_lines("include_rules.txt", include_rules)

    # Keep supported_sites.txt order for entries still backed by a rule, then append missing rules
    def clean_match_rule(pattern):
        return pattern.replace("*://*.", "").replace("/*", "")

    all_rules = match_rules + include_rules
    supported = []
    with open("supported_sites.txt", 'r', encoding='utf-8') as f:
        existing = [line.rstrip("\n") for line in f if line.strip()]
    for entry in existing:
        if entry in all_rules or any(entry == clean_match_rule(r) or entry in r for r in all_rules):
            supported.append(entry)
    for rule in all_rules:
        if not any(entry == rule or entry == clean_match_rule(rule) or entry in rule for entry in supported):
            supported.append(rule)
    write_lines("supported_sites.txt", supported)

def modify_script_OUJS(file_path, output_file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()

            content = content.replace("Unlicense", "0BSD")
            # downloadURL
            content = content.replace("https://codeberg.org/gongchandang49/bypass-all-shortlinks-debloated/raw/branch/main/Bypass_All_Shortlinks.user.js", "https://openuserjs.org/install/gongchandang49/Bypass_All_Shortlinks_Debloated.user.js")
            # updateURL
            content = content.replace("https://codeberg.org/gongchandang49/bypass-all-shortlinks-debloated/raw/branch/main/Bypass_All_Shortlinks.meta.js", "https://openuserjs.org/meta/gongchandang49/Bypass_All_Shortlinks_Debloated.meta.js")
            
            # icon size smfh
            content = content.replace("https://cdn-icons-png.flaticon.com/512/14025/14025295.png", "https://cdn-icons-png.flaticon.com/256/14025/14025295.png")

            if not content.endswith('\n'):
                content += '\n'

        with open(output_file_path, 'w', encoding='utf-8') as file:
            file.write(content)

        print("OUJS version exported successfully.")

    except FileNotFoundError:
        print(f"File '{file_path}' not found.")
    except Exception as e:
        print(f"An error occurred: {e}")


def download_psa_bypass():
    url = "https://cyan-n1d3.codeberg.page/PSAbypass/psa.wf-bypass.js"
    output_file = "extra_bypasses/psa-wf.user.js"
    headers = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36' }
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        with open(output_file, 'wb') as f:
            f.write(response.content)
        print(f"Downloaded psa-wf.user.js")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"Error downloading file: {e}")
        return False
    except IOError as e:
        print(f"Error writing file: {e}")
        return False


def main():
    #download_psa_bypass()
    extra = "./extra_bypasses"
    target_file = "Bypass_All_Shortlinks.user.js"
    process_js_files(extra, target_file)
    print("TXT files generated.")
    generate_metadata_file("Bypass_All_Shortlinks.user.js", "Bypass_All_Shortlinks.meta.js")
    modify_script_OUJS("Bypass_All_Shortlinks.user.js", "share/BASD-OUJS.user.js")

if __name__ == "__main__":
    main()
