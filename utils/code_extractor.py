import re
import io
import zipfile
import html
from typing import Dict, List, Tuple

def extract_files_from_agent_outputs(agent_outputs: Dict[str, str]) -> Dict[str, str]:
    """
    Parses agent outputs dictionary (PM, Backend, Frontend, Tester, DevOps, Documentation)
    and extracts individual code files based on headers, comments, and code block signatures.
    Returns a dictionary mapping relative file paths to file contents.
    """
    extracted_files: Dict[str, str] = {}

    path_header_regex = re.compile(
        r'(?:###+|####+|#####+|^|\n)\s*(?:[`*\s])*([a-zA-Z0-9_\-./\\]+\.[a-zA-Z0-9]+|Dockerfile|docker-compose\.yml)(?:[`*\s])*\n\s*```([a-zA-Z0-9_+#-]*)\n(.*?)```',
        re.DOTALL | re.IGNORECASE
    )

    code_block_regex = re.compile(
        r'```([a-zA-Z0-9_+#-]*)\n(.*?)```',
        re.DOTALL
    )

    # First pass: Look for explicit file path annotations in headers
    for agent_key, output_text in agent_outputs.items():
        if not output_text or agent_key == "FullReport":
            continue

        matches = path_header_regex.findall(output_text)
        for path_match, lang_match, code_content in matches:
            clean_path = path_match.strip().replace('\\', '/')
            if len(clean_path) > 2 and not clean_path.startswith("http"):
                extracted_files[clean_path] = code_content.strip()

    # Second pass: Check inline top-line comments inside code blocks
    for agent_key, output_text in agent_outputs.items():
        if not output_text or agent_key == "FullReport":
            continue

        for lang, code_content in code_block_regex.findall(output_text):
            code_str = code_content.strip()
            if not code_str:
                continue

            lines = code_str.splitlines()
            first_line = lines[0].strip()
            path_comment_match = re.match(
                r'^(?:#|//|<!--|\*|--)\s*(?:file:?\s*)?([a-zA-Z0-9_\-./\\]+\.[a-zA-Z0-9]+|Dockerfile|docker-compose\.yml)\b',
                first_line,
                re.IGNORECASE
            )

            if path_comment_match:
                file_path = path_comment_match.group(1).replace('\\', '/').strip()
                if file_path not in extracted_files:
                    extracted_files[file_path] = code_str
                    continue

            agent_dir_map = {
                "Backend": "backend",
                "Frontend": "frontend",
                "Tester": "tests",
                "DevOps": "devops"
            }

            prefix = agent_dir_map.get(agent_key, "src")
            lang_lower = lang.lower()

            if "dockerfile" in code_str.lower() or lang_lower == "dockerfile" or "FROM python" in code_str:
                if "Dockerfile" not in extracted_files:
                    extracted_files["Dockerfile"] = code_str
            elif "services:" in code_str and "version:" in code_str:
                if "docker-compose.yml" not in extracted_files:
                    extracted_files["docker-compose.yml"] = code_str
            elif "def test_" in code_str or "import pytest" in code_str:
                test_path = f"tests/test_{agent_key.lower()}.py"
                if test_path not in extracted_files:
                    extracted_files[test_path] = code_str
            elif lang_lower in ["py", "python"]:
                if agent_key == "Backend" and "backend/main.py" not in extracted_files:
                    extracted_files["backend/main.py"] = code_str
                elif agent_key == "Frontend" and "frontend/app.py" not in extracted_files:
                    extracted_files["frontend/app.py"] = code_str
                else:
                    file_name = f"{prefix}/app_{len(extracted_files)+1}.py"
                    if file_name not in extracted_files:
                        extracted_files[file_name] = code_str
            elif lang_lower in ["sql"]:
                extracted_files["backend/schema.sql"] = code_str
            elif lang_lower in ["html"]:
                extracted_files["frontend/index.html"] = code_str
            elif lang_lower in ["css"]:
                extracted_files["frontend/styles.css"] = code_str
            elif lang_lower in ["js", "jsx", "javascript", "ts", "typescript"]:
                extracted_files["frontend/src/App.js"] = code_str

    if "Documentation" in agent_outputs and agent_outputs["Documentation"]:
        extracted_files["README.md"] = agent_outputs["Documentation"].strip()
    elif "FullReport" in agent_outputs and agent_outputs["FullReport"]:
        extracted_files["README.md"] = agent_outputs["FullReport"].strip()

    return extracted_files

def get_standalone_frontend_html(extracted_files: Dict[str, str], raw_frontend_md: str = "") -> str:
    """
    Bundles HTML, CSS, and JS files into a single runnable HTML string for live preview.
    If no explicit index.html is present, creates an interactive preview shell based on the specifications.
    """
    html_content = ""
    css_content = ""
    js_content = ""

    # Look for extracted HTML/CSS/JS files
    for path, content in extracted_files.items():
        clean_p = path.lower()
        if clean_p.endswith(".html") or clean_p == "index.html":
            html_content = content
        elif clean_p.endswith(".css"):
            css_content += f"\n{content}"
        elif clean_p.endswith(".js") or clean_p.endswith(".jsx"):
            js_content += f"\n{content}"

    # If no html file was extracted, look for html blocks in raw frontend markdown
    if not html_content and raw_frontend_md:
        html_blocks = re.findall(r'```html\n(.*?)```', raw_frontend_md, re.DOTALL | re.IGNORECASE)
        if html_blocks:
            html_content = html_blocks[0].strip()

    if html_content:
        # Inject CSS and JS if separate
        if css_content and "<style>" not in html_content:
            if "</head>" in html_content:
                html_content = html_content.replace("</head>", f"<style>{css_content}</style></head>")
            else:
                html_content = f"<style>{css_content}</style>\n" + html_content

        if js_content and "<script>" not in html_content:
            if "</body>" in html_content:
                html_content = html_content.replace("</body>", f"<script>{js_content}</script></body>")
            else:
                html_content = html_content + f"\n<script>{js_content}</script>"
        return html_content

    # If no raw HTML was found (e.g. Streamlit app generated), build a dynamic responsive web app dashboard shell
    title = "Generated Application Interface"
    
    # Detect project type from raw_frontend_md or extracted files
    md_lower = raw_frontend_md.lower()
    
    if "e-commerce" in md_lower or "commerce" in md_lower or "store" in md_lower or "product" in md_lower or "shopping" in md_lower:
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🛒 Multi-Vendor E-Commerce Platform</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        body { background: #0b0f17; color: #e2e8f0; font-family: 'Plus Jakarta Sans', system-ui, sans-serif; }
        .glass { background: rgba(18, 24, 38, 0.75); backdrop-filter: blur(16px); border: 1px solid rgba(212, 175, 55, 0.2); }
        .gold-gradient { background: linear-gradient(135deg, #d4af37 0%, #f3e5ab 50%, #996515 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .btn-gold { background: linear-gradient(135deg, #d4af37 0%, #b8860b 100%); color: #0b0f17; }
        .btn-gold:hover { background: linear-gradient(135deg, #f3e5ab 0%, #d4af37 100%); }
    </style>
</head>
<body class="min-h-screen p-4 md:p-6">
    <div class="max-w-7xl mx-auto space-y-6">
        <!-- Navigation Bar -->
        <header class="glass rounded-2xl p-4 flex flex-wrap justify-between items-center shadow-2xl gap-4">
            <div class="flex items-center gap-3">
                <div class="w-11 h-11 rounded-xl bg-amber-500/20 border border-amber-500/40 flex items-center justify-center text-2xl shadow-lg">🛒</div>
                <div>
                    <h1 class="font-extrabold text-xl tracking-tight gold-gradient">AuraCart Enterprise</h1>
                    <p class="text-xs text-amber-300/70 font-mono">Multi-Vendor Microservices Engine</p>
                </div>
            </div>

            <!-- Search Bar -->
            <div class="flex-1 max-w-md mx-4">
                <div class="relative">
                    <i class="fa-solid fa-magnifying-glass absolute left-3.5 top-3 text-slate-400 text-sm"></i>
                    <input type="text" placeholder="Search 140,000+ products, vendors, categories..." class="w-full pl-10 pr-4 py-2 bg-slate-900/90 border border-slate-700/80 rounded-xl text-sm focus:outline-none focus:border-amber-500 text-slate-200">
                </div>
            </div>

            <div class="flex items-center gap-3">
                <button onclick="alert('Cart opened! 3 items inside.')" class="relative px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-700 text-sm transition flex items-center gap-2">
                    <i class="fa-solid fa-cart-shopping text-amber-400"></i>
                    <span class="font-semibold text-xs text-slate-200">Cart</span>
                    <span class="bg-amber-500 text-slate-950 text-xs font-bold px-1.5 py-0.5 rounded-full">3</span>
                </button>
                <button onclick="alert('Vendor Portal Redirect')" class="btn-gold font-bold text-xs px-4 py-2 rounded-xl shadow-lg transition">
                    + Vendor Dashboard
                </button>
            </div>
        </header>

        <!-- Stats Bar -->
        <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div class="glass rounded-xl p-4 border-l-4 border-l-amber-500">
                <div class="text-xs text-slate-400 font-semibold uppercase tracking-wider">Gross Sales</div>
                <div class="text-2xl font-black text-amber-400 mt-1">$482,910</div>
                <div class="text-xs text-emerald-400 mt-1">↑ 24.5% vs last month</div>
            </div>
            <div class="glass rounded-xl p-4 border-l-4 border-l-cyan-500">
                <div class="text-xs text-slate-400 font-semibold uppercase tracking-wider">Active Vendors</div>
                <div class="text-2xl font-black text-cyan-400 mt-1">1,420</div>
                <div class="text-xs text-cyan-300 mt-1">Verified micro-stores</div>
            </div>
            <div class="glass rounded-xl p-4 border-l-4 border-l-emerald-500">
                <div class="text-xs text-slate-400 font-semibold uppercase tracking-wider">Stripe Orders</div>
                <div class="text-2xl font-black text-emerald-400 mt-1">18,940</div>
                <div class="text-xs text-slate-400 mt-1">Real-time webhooks</div>
            </div>
            <div class="glass rounded-xl p-4 border-l-4 border-l-purple-500">
                <div class="text-xs text-slate-400 font-semibold uppercase tracking-wider">API Latency</div>
                <div class="text-2xl font-black text-purple-400 mt-1">18ms</div>
                <div class="text-xs text-purple-300 mt-1">FastAPI + Redis Cache</div>
            </div>
        </div>

        <!-- Featured Products & Storefront -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <!-- Product Grid -->
            <div class="md:col-span-2 space-y-4">
                <div class="flex justify-between items-center">
                    <h2 class="text-lg font-bold text-slate-100 flex items-center gap-2">
                        <i class="fa-solid fa-fire text-amber-400"></i> Featured Multi-Vendor Products
                    </h2>
                    <span class="text-xs text-amber-400/80 cursor-pointer hover:underline" onclick="alert('Filtered by Trending')">View All (1,420)</span>
                </div>

                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <!-- Product 1 -->
                    <div class="glass rounded-2xl p-4 space-y-3 hover:border-amber-500/50 transition">
                        <div class="h-36 rounded-xl bg-gradient-to-tr from-slate-950 to-slate-800 border border-slate-800 flex items-center justify-center text-4xl relative overflow-hidden">
                            🎧
                            <span class="absolute top-2 right-2 bg-amber-500/20 border border-amber-400/40 text-amber-300 text-[10px] font-bold px-2 py-0.5 rounded-full">Top Seller</span>
                        </div>
                        <div>
                            <div class="text-xs text-amber-400 font-semibold">TechPro Audio Ltd.</div>
                            <h3 class="font-bold text-slate-200 text-sm">Wireless ANC Studio Headphones</h3>
                            <p class="text-xs text-slate-400 mt-1">Spatial Audio • 40hr Battery • USB-C Fast Charge</p>
                        </div>
                        <div class="flex justify-between items-center pt-2 border-t border-slate-800">
                            <span class="text-lg font-extrabold text-amber-400">$249.99</span>
                            <button onclick="alert('Added Wireless ANC Headphones to cart!')" class="btn-gold font-bold text-xs px-3 py-1.5 rounded-lg">
                                Add to Cart
                            </button>
                        </div>
                    </div>

                    <!-- Product 2 -->
                    <div class="glass rounded-2xl p-4 space-y-3 hover:border-amber-500/50 transition">
                        <div class="h-36 rounded-xl bg-gradient-to-tr from-slate-950 to-slate-800 border border-slate-800 flex items-center justify-center text-4xl relative overflow-hidden">
                            ⌚
                            <span class="absolute top-2 right-2 bg-cyan-500/20 border border-cyan-400/40 text-cyan-300 text-[10px] font-bold px-2 py-0.5 rounded-full">New Release</span>
                        </div>
                        <div>
                            <div class="text-xs text-cyan-400 font-semibold">Titan Wearables</div>
                            <h3 class="font-bold text-slate-200 text-sm">Smart Health & Fitness Watch v4</h3>
                            <p class="text-xs text-slate-400 mt-1">ECG Monitor • OLED Display • 50m Waterproof</p>
                        </div>
                        <div class="flex justify-between items-center pt-2 border-t border-slate-800">
                            <span class="text-lg font-extrabold text-amber-400">$189.50</span>
                            <button onclick="alert('Added Smart Watch to cart!')" class="btn-gold font-bold text-xs px-3 py-1.5 rounded-lg">
                                Add to Cart
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Checkout / Order Simulator -->
            <div class="glass rounded-2xl p-5 space-y-4 shadow-2xl">
                <h3 class="font-bold text-base text-slate-100 flex items-center gap-2">
                    <i class="fa-solid fa-credit-card text-amber-400"></i> Real-time Checkout Test
                </h3>
                <div class="space-y-3">
                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1">Select Vendor</label>
                        <select class="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-xs text-slate-200 focus:outline-none focus:border-amber-500">
                            <option>TechPro Audio Ltd. (Stripe Connect)</option>
                            <option>Titan Wearables (PayPal Enterprise)</option>
                        </select>
                    </div>
                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1">Coupon Code</label>
                        <input type="text" value="AURA2026_DISCOUNT" class="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-xs text-slate-200 focus:outline-none focus:border-amber-500">
                    </div>
                    <div class="p-3 bg-slate-900/90 rounded-xl space-y-1 text-xs border border-slate-800">
                        <div class="flex justify-between text-slate-400"><span>Subtotal:</span><span>$439.49</span></div>
                        <div class="flex justify-between text-emerald-400"><span>Discount (15%):</span><span>-$65.92</span></div>
                        <div class="flex justify-between font-bold text-amber-400 text-sm pt-1 border-t border-slate-800"><span>Total:</span><span>$373.57</span></div>
                    </div>
                    <button onclick="alert('🎉 Payment Processed via Stripe API Webhook!')" class="w-full py-2.5 btn-gold font-bold text-xs rounded-xl transition shadow-xl">
                        🚀 Process Instant Checkout
                    </button>
                </div>
            </div>
        </div>
    </div>
</body>
</html>"""

    elif "code" in md_lower or "reviewer" in md_lower or "security" in md_lower or "pr" in md_lower or "github" in md_lower:
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>⚡ AI Code Reviewer SaaS</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        body { background: #090d16; color: #f1f5f9; font-family: system-ui, sans-serif; }
        .glass { background: rgba(15, 23, 42, 0.8); backdrop-filter: blur(14px); border: 1px solid rgba(56, 189, 248, 0.2); }
    </style>
</head>
<body class="min-h-screen p-4 md:p-6">
    <div class="max-w-7xl mx-auto space-y-6">
        <!-- Header -->
        <header class="glass rounded-2xl p-4 flex justify-between items-center shadow-2xl">
            <div class="flex items-center gap-3">
                <div class="w-10 h-10 rounded-xl bg-cyan-500/20 border border-cyan-400/40 flex items-center justify-center text-xl text-cyan-400 font-bold shadow-lg">⚡</div>
                <div>
                    <h1 class="font-extrabold text-lg text-cyan-400">CodeGuard AI SaaS</h1>
                    <p class="text-xs text-slate-400">Automated GitHub Pull Request & OWASP Security Scanner</p>
                </div>
            </div>
            <div class="flex items-center gap-3">
                <span class="px-3 py-1 bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 rounded-full text-xs font-semibold">● GitHub App Connected</span>
                <button onclick="alert('Triggering Full Repository Scan...')" class="px-4 py-2 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold text-xs transition">
                    + Scan New PR
                </button>
            </div>
        </header>

        <!-- Stats Matrix -->
        <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div class="glass rounded-xl p-4 border-l-4 border-l-cyan-500">
                <div class="text-xs text-slate-400 font-semibold">PULL REQUESTS SCANNED</div>
                <div class="text-2xl font-bold text-cyan-400 mt-1">4,892</div>
                <div class="text-xs text-emerald-400 mt-1">100% Automated Coverage</div>
            </div>
            <div class="glass rounded-xl p-4 border-l-4 border-l-rose-500">
                <div class="text-xs text-slate-400 font-semibold">SECURITY VULNERABILITIES DETECTED</div>
                <div class="text-2xl font-bold text-rose-400 mt-1">142</div>
                <div class="text-xs text-rose-300 mt-1">OWASP Top 10 Guard active</div>
            </div>
            <div class="glass rounded-xl p-4 border-l-4 border-l-emerald-500">
                <div class="text-xs text-slate-400 font-semibold">CODE QUALITY SCORE</div>
                <div class="text-2xl font-bold text-emerald-400 mt-1">94.8%</div>
                <div class="text-xs text-slate-400 mt-1">A+ Security Grade</div>
            </div>
            <div class="glass rounded-xl p-4 border-l-4 border-l-amber-500">
                <div class="text-xs text-slate-400 font-semibold">AVG REVIEW TIME</div>
                <div class="text-2xl font-bold text-amber-400 mt-1">2.4s</div>
                <div class="text-xs text-amber-300 mt-1">Groq LPU Speed</div>
            </div>
        </div>

        <!-- PR Review Live Console -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div class="md:col-span-2 glass rounded-2xl p-6 space-y-4">
                <h2 class="text-base font-bold text-slate-100 flex items-center gap-2">
                    <i class="fa-solid fa-code-pull-request text-cyan-400"></i> Recent Pull Request Audits
                </h2>
                <div class="space-y-3">
                    <div class="p-4 bg-slate-900/90 rounded-xl border border-slate-800 space-y-2">
                        <div class="flex justify-between items-center">
                            <span class="font-bold text-sm text-cyan-300">PR #108 — Refactor JWT Auth Middleware</span>
                            <span class="px-2.5 py-0.5 bg-rose-500/20 text-rose-300 rounded-full text-xs font-bold">1 Critical Bug</span>
                        </div>
                        <p class="text-xs text-slate-400 font-mono">auth/jwt_handler.py: Line 44 — Hardcoded secret token string fallback detected.</p>
                        <div class="flex gap-2 text-[11px] pt-1">
                            <button onclick="alert('Inline comment posted to GitHub PR #108')" class="text-cyan-400 hover:underline">Post GitHub Comment</button>
                            <span class="text-slate-600">•</span>
                            <button onclick="alert('Auto-fix patch generated')" class="text-emerald-400 hover:underline">Apply AI Auto-Fix</button>
                        </div>
                    </div>
                </div>
            </div>

            <div class="glass rounded-2xl p-6 space-y-4">
                <h3 class="font-bold text-base text-slate-100 flex items-center gap-2">
                    <i class="fa-solid fa-gears text-cyan-400"></i> Live Scan Playground
                </h3>
                <div>
                    <label class="block text-xs font-semibold text-slate-400 mb-1">Paste Python/JS Code Snippet</label>
                    <textarea rows="5" class="w-full p-3 bg-slate-950 border border-slate-800 rounded-xl text-xs font-mono text-cyan-300 focus:outline-none focus:border-cyan-500">def authenticate(user, password):
    # DANGER: SQL Injection Risk
    query = f"SELECT * FROM users WHERE username='{user}' AND pass='{password}'"
    return db.execute(query)</textarea>
                </div>
                <button onclick="alert('🔍 Vulnerability Found: SQL Injection on Line 3! Use parameterized queries db.execute(query, (user, password)).')" class="w-full py-2.5 bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold text-xs rounded-xl shadow-lg transition">
                    ⚡ Run AI Static Analysis
                </button>
            </div>
        </div>
    </div>
</body>
</html>"""

    elif "fitness" in md_lower or "workout" in md_lower or "calorie" in md_lower or "macro" in md_lower:
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🏋️ AI Fitness & Calorie Tracker</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        body { background: #0f172a; color: #f8fafc; font-family: system-ui, sans-serif; }
        .glass { background: rgba(30, 41, 59, 0.7); backdrop-filter: blur(14px); border: 1px solid rgba(16, 185, 129, 0.2); }
    </style>
</head>
<body class="min-h-screen p-4 md:p-6">
    <div class="max-w-7xl mx-auto space-y-6">
        <header class="glass rounded-2xl p-4 flex justify-between items-center shadow-2xl">
            <div class="flex items-center gap-3">
                <div class="w-10 h-10 rounded-xl bg-emerald-500/20 border border-emerald-400/40 flex items-center justify-center text-xl text-emerald-400 font-bold">🏋️</div>
                <div>
                    <h1 class="font-extrabold text-lg text-emerald-400">PulseFit AI Coach</h1>
                    <p class="text-xs text-slate-400">Mobile-First Workout & Caloric Macro Tracker</p>
                </div>
            </div>
            <button onclick="alert('Workout Logging Form Opened')" class="px-4 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-xs rounded-xl shadow-lg transition">
                + Log Workout
            </button>
        </header>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div class="glass rounded-2xl p-6 space-y-4 md:col-span-2">
                <h2 class="font-bold text-base text-slate-100 flex items-center gap-2">
                    <i class="fa-solid fa-fire text-amber-400"></i> Daily Macro Summary
                </h2>
                <div class="grid grid-cols-3 gap-4 text-center">
                    <div class="p-3 bg-slate-900/80 rounded-xl border border-slate-800">
                        <div class="text-xs text-slate-400">Calories</div>
                        <div class="text-xl font-bold text-emerald-400">1,940 / 2,400</div>
                    </div>
                    <div class="p-3 bg-slate-900/80 rounded-xl border border-slate-800">
                        <div class="text-xs text-slate-400">Protein</div>
                        <div class="text-xl font-bold text-cyan-400">165g / 180g</div>
                    </div>
                    <div class="p-3 bg-slate-900/80 rounded-xl border border-slate-800">
                        <div class="text-xs text-slate-400">Carbs</div>
                        <div class="text-xl font-bold text-amber-400">210g / 250g</div>
                    </div>
                </div>
            </div>

            <div class="glass rounded-2xl p-6 space-y-4">
                <h3 class="font-bold text-base text-slate-100 flex items-center gap-2">
                    <i class="fa-solid fa-robot text-emerald-400"></i> AI Workout Advice
                </h3>
                <div class="p-3 bg-slate-900/90 rounded-xl border border-slate-800 text-xs text-slate-300 leading-relaxed">
                    "Based on your 185kg Deadlift PR today, increase your recovery intake by 25g protein and aim for 8 hours sleep tonight!"
                </div>
                <button onclick="alert('AI Diet Plan Updated')" class="w-full py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-xs rounded-xl shadow-md">
                    Generate Tomorrow's Routine
                </button>
            </div>
        </div>
    </div>
</body>
</html>"""

    # Extract project title dynamically from markdown if available
    title_match = re.search(r'#+\s*([^\n#]+)', raw_frontend_md)
    proj_title = title_match.group(1).strip() if title_match else "Generated Application Interface"
    if proj_title.startswith("1.") or proj_title.startswith("UI"):
        proj_title = "AI Software Application"

    # Generic Fallback Shell
    preview_shell = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(proj_title)}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        body {{ background-color: #0f172a; color: #f8fafc; font-family: system-ui, sans-serif; }}
        .glass {{ background: rgba(30, 41, 59, 0.7); backdrop-filter: blur(12px); border: 1px solid rgba(212, 175, 55, 0.2); }}
    </style>
</head>
<body class="min-h-screen p-6">
    <div class="max-w-6xl mx-auto space-y-6">
        <!-- Header Nav -->
        <header class="glass rounded-2xl p-4 flex justify-between items-center shadow-xl">
            <div class="flex items-center gap-3">
                <div class="w-10 h-10 rounded-xl bg-amber-500 flex items-center justify-center font-bold text-slate-950 text-xl shadow-lg">⚡</div>
                <div>
                    <h1 class="font-bold text-lg text-amber-400">{html.escape(proj_title)}</h1>
                    <p class="text-xs text-slate-400">Live Web Application Sandbox</p>
                </div>
            </div>
            <div class="flex gap-3">
                <button onclick="alert('Notification Center Opened!')" class="px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-sm transition">
                    <i class="fa-regular fa-bell"></i>
                </button>
                <button onclick="alert('Primary action triggered!')" class="px-4 py-2 rounded-xl bg-amber-500 hover:bg-amber-400 text-slate-950 font-semibold text-sm transition shadow-md">
                    + New Resource
                </button>
            </div>
        </header>

        <!-- Stats Bar -->
        <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div class="glass rounded-xl p-4 space-y-1">
                <div class="text-xs text-slate-400 font-medium">TOTAL USERS</div>
                <div class="text-2xl font-bold text-amber-400">12,450</div>
                <div class="text-xs text-emerald-400">↑ 18% this month</div>
            </div>
            <div class="glass rounded-xl p-4 space-y-1">
                <div class="text-xs text-slate-400 font-medium">ACTIVE SESSIONS</div>
                <div class="text-2xl font-bold text-cyan-400">1,280</div>
                <div class="text-xs text-cyan-300">Live WebSockets</div>
            </div>
            <div class="glass rounded-xl p-4 space-y-1">
                <div class="text-xs text-slate-400 font-medium">API LATENCY</div>
                <div class="text-2xl font-bold text-emerald-400">24ms</div>
                <div class="text-xs text-slate-400">Groq Acceleration</div>
            </div>
            <div class="glass rounded-xl p-4 space-y-1">
                <div class="text-xs text-slate-400 font-medium">SYSTEM STATUS</div>
                <div class="text-2xl font-bold text-emerald-400">100%</div>
                <div class="text-xs text-emerald-400">All Microservices Healthy</div>
            </div>
        </div>

        <!-- Main Interactive Content Grid -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div class="md:col-span-2 glass rounded-2xl p-6 space-y-4 shadow-xl">
                <h2 class="text-lg font-bold text-slate-100 flex items-center gap-2">
                    <i class="fa-solid fa-list-check text-amber-400"></i> Active Workflows & Services
                </h2>
                <div class="space-y-3">
                    <div class="p-4 bg-slate-900/60 rounded-xl flex justify-between items-center border border-slate-800 hover:border-amber-500/40 transition">
                        <div>
                            <div class="font-semibold text-sm text-slate-200">Authentication & JWT Service</div>
                            <div class="text-xs text-slate-400">REST API • /api/v1/auth/login</div>
                        </div>
                        <span class="px-3 py-1 bg-emerald-500/20 text-emerald-300 rounded-full text-xs font-semibold">Active</span>
                    </div>
                    <div class="p-4 bg-slate-900/60 rounded-xl flex justify-between items-center border border-slate-800 hover:border-amber-500/40 transition">
                        <div>
                            <div class="font-semibold text-sm text-slate-200">Core Business Logic Service</div>
                            <div class="text-xs text-slate-400">FastAPI Engine • PostgreSQL DB</div>
                        </div>
                        <span class="px-3 py-1 bg-emerald-500/20 text-emerald-300 rounded-full text-xs font-semibold">Active</span>
                    </div>
                    <div class="p-4 bg-slate-900/60 rounded-xl flex justify-between items-center border border-slate-800 hover:border-amber-500/40 transition">
                        <div>
                            <div class="font-semibold text-sm text-slate-200">QA Automated Test Suite</div>
                            <div class="text-xs text-slate-400">Pytest • 100% Endpoints Covered</div>
                        </div>
                        <span class="px-3 py-1 bg-cyan-500/20 text-cyan-300 rounded-full text-xs font-semibold">Passed</span>
                    </div>
                </div>
            </div>

            <!-- Form Sidebar -->
            <div class="glass rounded-2xl p-6 space-y-4 shadow-xl">
                <h2 class="text-lg font-bold text-slate-100 flex items-center gap-2">
                    <i class="fa-solid fa-terminal text-amber-400"></i> Interactive Test Form
                </h2>
                <div class="space-y-3">
                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1">User Identifier</label>
                        <input type="text" value="admin@enterprise.ai" class="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-sm text-slate-200 focus:outline-none focus:border-amber-500">
                    </div>
                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1">Action Payload</label>
                        <select class="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-sm text-slate-200 focus:outline-none focus:border-amber-500">
                            <option>POST /api/v1/process</option>
                            <option>GET /api/v1/analytics</option>
                        </select>
                    </div>
                    <button onclick="alert('API Request Sent Successfully!')" class="w-full py-2.5 bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold text-sm rounded-xl transition shadow-lg">
                        🚀 Submit API Payload
                    </button>
                </div>
            </div>
        </div>
    </div>
</body>
</html>"""

    return preview_shell

def create_codebase_zip(file_dict: Dict[str, str]) -> bytes:
    """
    Creates an in-memory ZIP file containing all extracted project files.
    Returns bytes ready for Streamlit st.download_button.
    """
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for file_path, content in file_dict.items():
            zip_file.writestr(file_path, content)
    zip_buffer.seek(0)
    return zip_buffer.getvalue()
