"""
PDF Challan Generator - Creates printable traffic violation tickets
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch, cm
from reportlab.lib.colors import black, red, darkblue
from pathlib import Path
from datetime import datetime


class ChallanPDFGenerator:
    """
    Generate PDF challans for traffic violations
    """
    
    def __init__(self, output_dir='data/challans'):
        """
        Initialize PDF generator
        
        Args:
            output_dir: Directory to save PDFs
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_challan(self, violation_data):
        """
        Generate PDF challan from violation data
        
        Args:
            violation_data: Dictionary with violation details
            
        Returns:
            filepath: Path to generated PDF
        """
        # Generate filename
        plate = violation_data.get('plate', 'UNKNOWN')
        chal_id = violation_data.get('id', 0)
        filename = f"challan_{plate}_{chal_id}.pdf"
        filepath = self.output_dir / filename
        
        # Create PDF
        c = canvas.Canvas(str(filepath), pagesize=A4)
        width, height = A4
        
        # === HEADER ===
        # Title box
        c.setFillColor(darkblue)
        c.rect(1*cm, height - 3.5*cm, width - 2*cm, 2.5*cm, fill=True, stroke=False)
        
        # Title text
        c.setFillColor(black)
        c.setFont("Helvetica-Bold", 24)
        c.drawCentredString(width/2, height - 2.5*cm, "TRAFFIC VIOLATION NOTICE")
        
        c.setFont("Helvetica", 12)
        c.drawCentredString(width/2, height - 3*cm, "Official Fine Notice")
        
        # === DEPARTMENT INFO ===
        c.setFont("Helvetica-Bold", 11)
        c.drawString(2*cm, height - 5*cm, "Traffic Police Department")
        c.setFont("Helvetica", 10)
        c.drawString(2*cm, height - 5.5*cm, "Automated Traffic Enforcement System")
        
        # === CHALLAN NUMBER ===
        c.setFont("Helvetica-Bold", 12)
        c.drawString(width - 6*cm, height - 5*cm, f"Challan No: {chal_id:06d}")
        
        # === VIOLATION DETAILS BOX ===
        y = height - 7*cm
        
        # Box background
        c.setFillColorRGB(0.95, 0.95, 0.95)
        c.rect(2*cm, y - 5*cm, width - 4*cm, 5.2*cm, fill=True, stroke=False)
        
        # Section title
        c.setFillColor(black)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(2.5*cm, y, "VIOLATION DETAILS")
        
        # Details
        y -= 0.8*cm
        c.setFont("Helvetica", 11)
        
        # License Plate
        c.drawString(2.5*cm, y, "License Plate:")
        c.setFont("Helvetica-Bold", 12)
        c.drawString(5.5*cm, y, violation_data.get('plate', 'N/A').upper())
        
        y -= 0.7*cm
        c.setFont("Helvetica", 11)
        c.drawString(2.5*cm, y, "Violation Type:")
        c.setFont("Helvetica-Bold", 12)
        c.drawString(5.5*cm, y, self._format_violation_type(violation_data.get('type', '')))
        
        y -= 0.7*cm
        c.setFont("Helvetica", 11)
        c.drawString(2.5*cm, y, "Date & Time:")
        c.setFont("Helvetica-Bold", 12)
        c.drawString(5.5*cm, y, str(violation_data.get('timestamp', '')))
        
        y -= 0.7*cm
        c.setFont("Helvetica", 11)
        c.drawString(2.5*cm, y, "Location:")
        c.setFont("Helvetica-Bold", 12)
        c.drawString(5.5*cm, y, violation_data.get('location', 'Auto-detected'))
        
        y -= 0.7*cm
        c.setFont("Helvetica", 11)
        c.drawString(2.5*cm, y, "Fine Amount:")
        c.setFillColor(red)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(5.5*cm, y, f"${violation_data.get('fine', 0):.2f}")
        
        # === VEHICLE OWNER INFO (if available) ===
        y -= 1.5*cm
        c.setFillColor(black)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(2.5*cm, y, "VEHICLE OWNER")
        
        y -= 0.8*cm
        c.setFont("Helvetica", 11)
        c.drawString(2.5*cm, y, "Name:")
        c.setFont("Helvetica-Bold", 12)
        c.drawString(5.5*cm, y, violation_data.get('owner_name', 'Not Available'))
        
        y -= 0.7*cm
        c.setFont("Helvetica", 11)
        c.drawString(2.5*cm, y, "Address:")
        c.setFont("Helvetica-Bold", 12)
        c.drawString(5.5*cm, y, violation_data.get('owner_address', 'Not Available'))
        
        # === VIOLATION IMAGE (if available) ===
        if violation_data.get('image_path'):
            try:
                img_path = violation_data['image_path']
                if Path(img_path).exists():
                    # Draw image box
                    c.drawImage(img_path, 
                               width - 6*cm, y - 1*cm, 
                               width=4*cm, height=3*cm,
                               preserveAspectRatio=True)
                    c.setStrokeColor(black)
                    c.rect(width - 6*cm, y - 1*cm, 4*cm, 3*cm)
            except Exception as e:
                print(f"Note: Could not add image: {e}")
        
        # === PAYMENT INSTRUCTIONS ===
        y_payment = height - 14*cm
        c.setFillColor(darkblue)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(2.5*cm, y_payment, "PAYMENT INSTRUCTIONS")
        
        y_payment -= 0.8*cm
        c.setFillColor(black)
        c.setFont("Helvetica", 10)
        
        instructions = [
            "1. Payment must be made within 30 days from the date of issue.",
            "2. Late payment will attract additional penalty.",
            "3. Pay online at: www.trafficpolice.gov.in/pay",
            "4. Or visit nearest traffic police station.",
            f"5. Quote Challan Number: {chal_id:06d} when paying."
        ]
        
        for i, line in enumerate(instructions):
            c.drawString(2.5*cm, y_payment - (i * 0.4*cm), line)
        
        # === FOOTER ===
        footer_y = 3*cm
        c.setFillColorRGB(0.9, 0.9, 0.9)
        c.rect(1*cm, footer_y - 0.5*cm, width - 2*cm, 1*cm, fill=True, stroke=False)
        
        c.setFillColor(black)
        c.setFont("Helvetica", 9)
        c.drawCentredString(width/2, footer_y - 0.3*cm, 
                           "This is a computer-generated notice. For queries, contact: help@trafficpolice.gov.in")
        
        # Save PDF
        c.save()
        
        return str(filepath)
    
    def _format_violation_type(self, v_type):
        """Format violation type for display"""
        format_map = {
            'no_helmet': 'Not Wearing Helmet',
            'helmet': 'Helmet Violation',
            'lane_discipline': 'Wrong-Way Driving',
            'triple_riding': 'Triple Riding (Excess Passengers)',
            'red_light': 'Red Light Jump',
            'speeding': 'Speed Limit Exceeded'
        }
        return format_map.get(v_type, v_type.replace('_', ' ').title())
    
    def generate_bulk_challans(self, violations_list):
        """
        Generate multiple challans
        
        Args:
            violations_list: List of violation data dictionaries
            
        Returns:
            list: Paths to generated PDFs
        """
        pdf_paths = []
        for violation in violations_list:
            try:
                path = self.generate_challan(violation)
                pdf_paths.append(path)
                print(f"✓ Generated: {path}")
            except Exception as e:
                print(f"✗ Failed to generate challan: {e}")
        
        return pdf_paths


# Example usage and testing
if __name__ == "__main__":
    # Test generation
    generator = ChallanPDFGenerator()
    
    test_violation = {
        'id': 1,
        'plate': 'ABC123',
        'type': 'no_helmet',
        'timestamp': '2026-03-18 12:34:56',
        'fine': 500,
        'location': 'Main Street Junction',
        'owner_name': 'John Doe',
        'owner_address': '123 Main Street, City',
        'image_path': None  # Add path if available
    }
    
    filepath = generator.generate_challan(test_violation)
    print(f"\n✓ Sample challan generated: {filepath}")
    print("Open this file to see the PDF challan format")
