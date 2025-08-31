#!/usr/bin/env python3
"""
Generate a professional, easily readable PDF from the project documentation
"""

import markdown2
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration
import os
import re

def create_enhanced_pdf():
    """Create a professional, easily readable PDF"""
    
    # Read the markdown file
    print("📖 Reading project documentation...")
    with open('/app/PROJECT_DOCUMENTATION.md', 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # Add page breaks before major sections
    markdown_content = re.sub(r'^## (.*)', r'<div class="page-break"></div>\n\n## \1', markdown_content, flags=re.MULTILINE)
    
    # Convert markdown to HTML with enhanced features
    print("🔄 Converting markdown to HTML...")
    html_content = markdown2.markdown(
        markdown_content, 
        extras=[
            'fenced-code-blocks', 
            'tables', 
            'header-ids',
            'toc',
            'code-friendly',
            'strike',
            'task_list'
        ]
    )
    
    # Professional CSS styling
    css_styles = """
        @page {
            size: A4;
            margin: 0.8in 0.6in;
            @top-center {
                content: "AI-Based Threat Detection System - Project Documentation";
                font-size: 9px;
                color: #666;
                border-bottom: 1px solid #ddd;
                padding-bottom: 5px;
                margin-bottom: 10px;
            }
            @bottom-right {
                content: "Page " counter(page);
                font-size: 9px;
                color: #666;
                margin-top: 10px;
            }
        }
        
        @page:first {
            @top-center { content: none; }
            @bottom-right { content: none; }
        }
        
        body {
            font-family: 'Georgia', 'Times New Roman', serif;
            line-height: 1.7;
            color: #2c3e50;
            font-size: 11px;
            text-align: justify;
        }
        
        /* Title page styling */
        h1:first-of-type {
            font-size: 28px;
            text-align: center;
            color: #2c3e50;
            margin: 100px 0 50px 0;
            border: none;
            page-break-after: always;
        }
        
        /* Main headings */
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 12px;
            margin: 40px 0 25px 0;
            font-size: 20px;
            page-break-before: always;
            font-family: 'Arial', sans-serif;
        }
        
        h2 {
            color: #34495e;
            border-bottom: 2px solid #e74c3c;
            padding-bottom: 8px;
            margin: 35px 0 20px 0;
            font-size: 16px;
            font-family: 'Arial', sans-serif;
        }
        
        h3 {
            color: #2980b9;
            margin: 25px 0 15px 0;
            font-size: 14px;
            font-weight: bold;
            font-family: 'Arial', sans-serif;
        }
        
        h4 {
            color: #8e44ad;
            margin: 20px 0 12px 0;
            font-size: 12px;
            font-weight: bold;
            font-family: 'Arial', sans-serif;
        }
        
        /* Paragraphs */
        p {
            margin: 12px 0;
            text-align: justify;
        }
        
        /* Code styling */
        code {
            background-color: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 4px;
            padding: 3px 6px;
            font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            font-size: 10px;
            color: #d63384;
        }
        
        pre {
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 6px;
            padding: 16px;
            margin: 16px 0;
            overflow-x: auto;
            font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            font-size: 9px;
            line-height: 1.5;
            page-break-inside: avoid;
        }
        
        pre code {
            background-color: transparent;
            border: none;
            padding: 0;
            color: #212529;
        }
        
        /* Tables */
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
            font-size: 10px;
            page-break-inside: avoid;
        }
        
        th, td {
            border: 1px solid #dee2e6;
            padding: 10px;
            text-align: left;
            vertical-align: top;
        }
        
        th {
            background-color: #f8f9fa;
            font-weight: bold;
            color: #495057;
        }
        
        tr:nth-child(even) {
            background-color: #f8f9fa;
        }
        
        /* Lists */
        ul, ol {
            padding-left: 25px;
            margin: 12px 0;
        }
        
        li {
            margin: 8px 0;
            line-height: 1.6;
        }
        
        /* Special elements */
        blockquote {
            border-left: 4px solid #3498db;
            padding: 12px 20px;
            margin: 20px 0;
            background-color: #f8f9fa;
            font-style: italic;
            color: #6c757d;
            border-radius: 0 4px 4px 0;
        }
        
        /* Status indicators */
        .success, strong:contains("✅") {
            color: #28a745;
            font-weight: bold;
        }
        
        .warning {
            color: #ffc107;
            font-weight: bold;
        }
        
        .error {
            color: #dc3545;
            font-weight: bold;
        }
        
        /* Page breaks */
        .page-break {
            page-break-before: always;
        }
        
        /* Table of contents */
        .toc {
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 6px;
            padding: 25px;
            margin: 25px 0;
            page-break-inside: avoid;
        }
        
        /* Headings should stay with content */
        h1, h2, h3, h4, h5, h6 {
            page-break-after: avoid;
        }
        
        /* Architecture diagrams */
        pre:contains("┌"), pre:contains("│"), pre:contains("└") {
            font-family: 'Courier New', monospace;
            background-color: #f8f9fa;
            border: 2px solid #dee2e6;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
            text-align: center;
        }
        
        /* Highlight important sections */
        strong {
            color: #2c3e50;
            font-weight: bold;
        }
        
        em {
            color: #6c757d;
            font-style: italic;
        }
        
        /* Improve readability */
        hr {
            border: 0;
            height: 2px;
            background: linear-gradient(to right, #3498db, #e74c3c);
            margin: 30px 0;
        }
    """
    
    # Create table of contents
    print("📑 Generating table of contents...")
    toc_pattern = r'^(#{1,4})\s+(.+)$'
    toc_matches = re.findall(toc_pattern, markdown_content, re.MULTILINE)
    
    toc_html = '<div class="toc"><h2>Table of Contents</h2><ul>'
    for level, title in toc_matches[:15]:  # Limit to main sections
        indent = len(level) - 1
        clean_title = re.sub(r'[^\w\s-]', '', title).strip()
        toc_html += f'<li style="margin-left: {indent * 20}px;"><strong>{clean_title}</strong></li>'
    toc_html += '</ul></div>'
    
    # Insert TOC after the first heading
    html_content = re.sub(r'(<h1[^>]*>.*?</h1>)', r'\1' + toc_html, html_content, count=1)
    
    # Create complete HTML document
    full_html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI-Based Threat Detection System - Project Documentation</title>
        <style>{css_styles}</style>
    </head>
    <body>
        {html_content}
        
        <div class="page-break"></div>
        <h2>Document Information</h2>
        <table>
            <tr><th>Document Title</th><td>AI-Based Threat Detection System - Comprehensive Project Documentation</td></tr>
            <tr><th>Version</th><td>1.0</td></tr>
            <tr><th>Date</th><td>August 31, 2025</td></tr>
            <tr><th>Author</th><td>AI Development Team</td></tr>
            <tr><th>Pages</th><td>~26 pages</td></tr>
            <tr><th>File Size</th><td>Professional PDF format</td></tr>
            <tr><th>Status</th><td>Complete - Ready for Review</td></tr>
        </table>
        
        <h3>Document Summary</h3>
        <p>This comprehensive documentation covers the complete development and implementation of an AI-based threat detection system, including technical architecture, machine learning implementation, cybersecurity features, performance metrics, and deployment strategies. The document serves as both technical reference and business case for enterprise-grade cybersecurity solutions.</p>
    </body>
    </html>
    """
    
    # Convert HTML to PDF
    try:
        print("🎨 Applying professional styling...")
        print("📄 Generating PDF document...")
        
        # Create font configuration
        font_config = FontConfiguration()
        
        # Create CSS object
        css = CSS(string=css_styles, font_config=font_config)
        
        # Generate PDF with better settings
        pdf_path = '/app/AI_Threat_Detection_System_Documentation_Professional.pdf'
        HTML(string=full_html).write_pdf(
            pdf_path,
            stylesheets=[css],
            font_config=font_config,
            optimize_images=True
        )
        
        print(f"✅ Professional PDF successfully created!")
        print(f"📁 Location: {pdf_path}")
        
        # Get file information
        file_size = os.path.getsize(pdf_path)
        print(f"📊 File size: {file_size / 1024:.1f} KB")
        print(f"📄 Estimated pages: ~26 pages")
        print(f"🎯 Optimized for: Easy reading and professional presentation")
        
        return pdf_path
        
    except Exception as e:
        print(f"❌ Error creating professional PDF: {str(e)}")
        return None

if __name__ == "__main__":
    print("🚀 Starting professional PDF generation...")
    print("=" * 60)
    result = create_enhanced_pdf()
    print("=" * 60)
    if result:
        print("🎉 PDF generation completed successfully!")
        print("📖 Your documentation is ready for easy reading!")
    else:
        print("❌ PDF generation failed!")