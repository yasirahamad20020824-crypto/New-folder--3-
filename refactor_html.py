import os
import re

SOURCE_DIR = "downloaded_html"
TARGET_DIR = "templates"

if not os.path.exists(TARGET_DIR):
    os.makedirs(TARGET_DIR)

def get_base_html():
    with open(os.path.join(SOURCE_DIR, "dashboard.html"), "r", encoding="utf-8") as f:
        content = f.read()
    
    # Split into Top (up to main canvas) and Bottom (after main canvas)
    parts = content.split("<!-- Main Dashboard Canvas -->")
    top_part = parts[0]
    
    # Replace href="#" with actual links in sidebar
    nav_mapping = {
        '>Dashboard</span>':       f"href=\"{{{{ url_for('dashboard') }}}}\">Dashboard</span>",
        '>Students</span>':        f"href=\"{{{{ url_for('student_details') }}}}\">Students</span>",
        '>Attendance</span>':      f"href=\"{{{{ url_for('attendance') }}}}\">Attendance</span>",
        '>Academics</span>':       f"href=\"{{{{ url_for('marks') }}}}\">Academics</span>",
        '>Reports</span>':         f"href=\"{{{{ url_for('reports') }}}}\">Reports</span>",
        '>Settings</span>':        f"href=\"{{{{ url_for('settings') }}}}\">Settings</span>",
        '>User Management</span>': f"href=\"{{{{ url_for('settings') }}}}\">User Management</span>",
    }
    
    # Fix the "Add New Student" button to a link
    top_part = top_part.replace(
        'Add New Student',
        f'<a href="{{{{ url_for(\'student_registration\') }}}}" style="color:inherit;text-decoration:none;">Add New Student</a>'
    )
    
    sidebar_routes = [
        ('dashboard',   'Dashboard'),
        ('student_details', 'Students'),
        ('student_registration', 'Student Registration'),
        ('attendance',  'Attendance'),
        ('marks',       'Academics'),
        ('reports',     'Reports'),
        ('search',      'Search'),
        ('backup',      'Backup'),
        ('settings',    'Settings'),
        ('settings',    'User Management'),
    ]
    
    for route, label in sidebar_routes:
        pattern = rf'(href=")[^"]*("[^>]*>[\s\S]*?>{label}</span>)'
        replacement = rf'\1{{{{ url_for(\'{route}\') }}}}\2'
        top_part = re.sub(pattern, replacement, top_part, count=2)
    
    bottom_part = """    </main>
</div>
<!-- Micro-interaction Scripts -->
{% block scripts %}{% endblock %}
</body></html>"""
    
    base_html = top_part + "\n{% block content %}\n{% endblock %}\n" + bottom_part
    return base_html

def process_file(filename):
    with open(os.path.join(SOURCE_DIR, filename), "r", encoding="utf-8") as f:
        content = f.read()
    
    if filename in ["login.html", "signup.html", "splash.html"]:
        # Standalone files, just fix form submissions
        content = content.replace('onsubmit="return false;"', '')
        if filename == 'login.html':
            content = content.replace('id="loginForm"', 'id="loginForm" method="POST" action="{{ url_for(\'login\') }}"')
            # The JS handles the fake spinner, let's remove the e.preventDefault() so it actually posts
            content = content.replace('e.preventDefault();', '')
            content = content.replace("alert('Login successful! Redirecting to dashboard...');", "")
            content = content.replace("href=\"#\">Sign Up", "href=\"{{ url_for('signup') }}\">Sign Up")
        if filename == 'signup.html':
            content = content.replace('href="#">Login', 'href="{{ url_for(\'login\') }}">Login')
            content = content.replace('id="signupForm"', 'id="signupForm" method="POST" action="{{ url_for(\'signup\') }}"')
            content = content.replace('e.preventDefault();', '')
        
        with open(os.path.join(TARGET_DIR, filename), "w", encoding="utf-8") as f:
            f.write(content)
        return

    # Extract the main content block
    # Everything between <!-- Main Dashboard Canvas --> (or similar) and </main>
    if "<!-- Main Dashboard Canvas -->" in content:
        main_content = content.split("<!-- Main Dashboard Canvas -->")[1].split("</main>")[0]
    elif "<main" in content:
        # Find the start of <main> inner content
        main_start = content.find(">", content.find("<main")) + 1
        main_end = content.find("</main>")
        main_content = content[main_start:main_end]
    else:
        print(f"Could not find <main> in {filename}")
        main_content = content
        
    # Extract scripts if any
    scripts = ""
    if "<!-- Micro-interaction Scripts -->" in content:
        scripts = content.split("<!-- Micro-interaction Scripts -->")[1].split("</body>")[0]
    elif "<script>" in content.split("</main>")[-1]:
        scripts = content.split("</main>")[-1].split("</body>")[0]

    jinja_content = '{% extends "base.html" %}\n\n{% block content %}\n' + main_content + '\n{% endblock %}\n'
    
    if scripts.strip():
        # Remove any fixed script blocks from the extracted scripts that are already in base
        scripts = scripts.replace("<script>\n        // Simple entrance animation", "<script>\n        // Page scripts")
        jinja_content += '\n{% block scripts %}\n' + scripts.strip() + '\n{% endblock %}\n'
        
    # Fix local links inside content
    jinja_content = jinja_content.replace('onsubmit="return false;"', '')
    
    with open(os.path.join(TARGET_DIR, filename), "w", encoding="utf-8") as f:
        f.write(jinja_content)

print("Extracting base.html...")
with open(os.path.join(TARGET_DIR, "base.html"), "w", encoding="utf-8") as f:
    f.write(get_base_html())

for filename in os.listdir(SOURCE_DIR):
    if filename.endswith(".html"):
        print(f"Processing {filename}...")
        process_file(filename)

print("Refactoring complete.")
