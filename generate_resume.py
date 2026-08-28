import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_sample_resume():
    output_path = "sample_resume.pdf"
    doc = SimpleDocTemplate(output_path, pagesize=letter, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50)
    story = []
    
    styles = getSampleStyleSheet()
    
    name_style = ParagraphStyle(
        name='NameStyle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=5
    )
    
    section_style = ParagraphStyle(
        name='SectionStyle',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=colors.HexColor('#4F46E5'),
        spaceBefore=10,
        spaceAfter=5
    )
    
    body_style = ParagraphStyle(
        name='BodyStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155'),
        spaceAfter=8
    )

    # Header
    story.append(Paragraph("Sharath Kumar", name_style))
    story.append(Paragraph("AI/ML Engineer | Backend Developer", ParagraphStyle(name='Sub', parent=body_style, fontSize=11, fontName='Helvetica-Oblique', textColor=colors.HexColor('#64748B'))))
    story.append(Spacer(1, 10))
    
    # Summary
    story.append(Paragraph("Professional Summary", section_style))
    story.append(Paragraph(
        "Highly motivated engineer specializing in building scalable backend services and deep learning systems. "
        "Experienced in training natural language processing models, optimizing database workloads, and deploying APIs in cloud environments.",
        body_style
    ))
    
    # Skills & Technologies
    story.append(Paragraph("Skills & Technologies", section_style))
    story.append(Paragraph("<b>Languages:</b> Python, SQL, JavaScript, C++", body_style))
    story.append(Paragraph("<b>Backend & Web:</b> FastAPI, PostgreSQL, Docker, Git, REST APIs, System Design", body_style))
    story.append(Paragraph("<b>Machine Learning:</b> PyTorch, TensorFlow, Natural Language Processing, Vector Databases, Transformers", body_style))
    story.append(Paragraph("<b>Domains:</b> SaaS, Healthcare, E-Commerce", body_style))
    
    # Experience
    story.append(Paragraph("Work Experience", section_style))
    story.append(Paragraph("<b>AI/ML Engineer Intern</b> - VisionCraft AI (2025 - Present)", body_style))
    story.append(Paragraph(
        "• Researched and implemented self-attention architectures and transformer networks for semantic text analysis.<br/>"
        "• Built high-performance indexing pipelines using vector databases for question generation grounded in RAG contexts.<br/>"
        "• Quantized and optimized deep learning classification models for fast inferences on CPU environments.",
        body_style
    ))
    
    # Education
    story.append(Paragraph("Education", section_style))
    story.append(Paragraph("<b>B.E. in Electronics and Communication Engineering</b> - 7th Semester", body_style))
    
    doc.build(story)
    print(f"Successfully generated sample resume at: {os.path.abspath(output_path)}")

if __name__ == "__main__":
    generate_sample_resume()
