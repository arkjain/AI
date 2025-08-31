#!/usr/bin/env python3
"""
Convert PROJECT_DOCUMENTATION.md to PDF
"""

import markdown2
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration
import os

def convert_markdown_to_pdf():
    """Convert the project documentation from Markdown to PDF"""
    
    # Read the markdown file
    with open('/app/PROJECT_DOCUMENTATION.md', 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # Convert markdown to HTML
    html_content = markdown2.markdown(
        markdown_content, 
        extras=[
            'fenced-code-blocks', 
            'tables', 
            'header-ids',
            'toc',
            'code-friendly'
        ]
    )
    
    # Create CSS styling for professional PDF
    css_styles = """
        @page {
            size: A4;
            margin: 1in;
            @top-right {
                content: "AI Threat Detection System Documentation";
                font-size: 10px;
                color: #666;
            }
            @bottom-center {
                content: "Page " counter(page) " of " counter(pages);
                font-size: 10px;
                color: #666;
            }
        }
        
        body {
            font-family: 'Arial', sans-serif;
            line-height: 1.6;
            color: #333;
            font-size: 11px;
        }
        
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            font-size: 24px;
            page-break-before: always;
        }
        
        h1:first-of-type {
            page-break-before: avoid;
        }
        
        h2 {
            color: #34495e;
            border-bottom: 2px solid #e74c3c;
            padding-bottom: 5px;
            margin-top: 30px;
            font-size: 18px;
        }
        
        h3 {
            color: #2980b9;
            margin-top: 25px;
            font-size: 14px;
        }
        
        h4 {
            color: #8e44ad;
            margin-top: 20px;
            font-size: 12px;
        }
        
        code {
            background-color: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 3px;
            padding: 2px 4px;
            font-family: 'Courier New', monospace;
            font-size: 10px;
        }
        
        pre {
            background-color: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 5px;
            padding: 15px;
            overflow-x: auto;
            font-family: 'Courier New', monospace;
            font-size: 10px;
            line-height: 1.4;
        }
        
        pre code {
            background-color: transparent;
            border: none;
            padding: 0;
        }
        
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 15px 0;
            font-size: 10px;
        }
        
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        
        th {
            background-color: #f2f2f2;
            font-weight: bold;
        }
        
        .toc {
            background-color: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 5px;
            padding: 20px;
            margin: 20px 0;
        }
        
        .toc h2 {
            margin-top: 0;
            color: #2c3e50;
        }
        
        blockquote {
            border-left: 4px solid #3498db;
            padding-left: 15px;
            margin: 15px 0;
            font-style: italic;
            color: #666;
        }
        
        ul, ol {
            padding-left: 20px;
        }
        
        li {
            margin: 5px 0;
        }
        
        .highlight {
            background-color: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 3px;
            padding: 10px;
            margin: 10px 0;
        }
        
        .success {
            color: #27ae60;
            font-weight: bold;
        }
        
        .warning {
            color: #f39c12;
            font-weight: bold;
        }
        
        .error {
            color: #e74c3c;
            font-weight: bold;
        }
        
        .page-break {
            page-break-before: always;
        }
        
        /* Ensure code blocks don't break across pages poorly */
        pre {
            page-break-inside: avoid;
        }
        
        /* Keep headings with their content */
        h1, h2, h3, h4, h5, h6 {
            page-break-after: avoid;
        }
    """
    
    # Create complete HTML document
    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>AI-Based Threat Detection System - Project Documentation</title>
        <style>{css_styles}</style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """
    
    # Convert HTML to PDF
    try:
        print("Converting markdown to PDF...")
        
        # Create font configuration
        font_config = FontConfiguration()
        
        # Create CSS object
        css = CSS(string=css_styles, font_config=font_config)
        
        # Generate PDF
        pdf_path = '/app/AI_Threat_Detection_System_Documentation.pdf'
        HTML(string=full_html).write_pdf(
            pdf_path,
            stylesheets=[css],
            font_config=font_config
        )
        
        print(f"✅ PDF successfully created: {pdf_path}")
        
        # Get file size
        file_size = os.path.getsize(pdf_path)
        print(f"📄 File size: {file_size / 1024:.1f} KB")
        
        return pdf_path
        
    except Exception as e:
        print(f"❌ Error creating PDF: {str(e)}")
        return None

if __name__ == "__main__":
    convert_markdown_to_pdf()