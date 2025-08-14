#!/usr/bin/env python3
"""
Accessibility Test for Voice Assistant Web Interface

This script tests the web interface for accessibility compliance
and provides recommendations for improvements.
"""

import logging
from web_interface import app
from bs4 import BeautifulSoup
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AccessibilityTester:
    def __init__(self):
        self.app = app
        self.issues = []
        self.warnings = []
        self.passed = []
        
    def test_html_structure(self, html_content):
        """Test HTML structure for accessibility"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Test 1: Check for proper DOCTYPE
        if html_content.strip().startswith('<!DOCTYPE html>'):
            self.passed.append("✅ Proper DOCTYPE declaration")
        else:
            self.issues.append("❌ Missing or incorrect DOCTYPE")
        
        # Test 2: Check for lang attribute
        html_tag = soup.find('html')
        if html_tag and html_tag.get('lang'):
            self.passed.append("✅ HTML lang attribute present")
        else:
            self.issues.append("❌ Missing lang attribute on html element")
        
        # Test 3: Check for meta viewport
        viewport_meta = soup.find('meta', attrs={'name': 'viewport'})
        if viewport_meta:
            self.passed.append("✅ Viewport meta tag present")
        else:
            self.issues.append("❌ Missing viewport meta tag")
        
        # Test 4: Check for page title
        title = soup.find('title')
        if title and title.text.strip():
            self.passed.append(f"✅ Page title present: '{title.text.strip()}'")
        else:
            self.issues.append("❌ Missing or empty page title")
        
        # Test 5: Check for meta description
        description_meta = soup.find('meta', attrs={'name': 'description'})
        if description_meta:
            self.passed.append("✅ Meta description present")
        else:
            self.warnings.append("⚠️  Meta description missing (SEO improvement)")
    
    def test_form_elements(self, html_content):
        """Test form elements for accessibility"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Test form inputs
        inputs = soup.find_all(['input', 'select', 'textarea'])
        
        for input_elem in inputs:
            input_id = input_elem.get('id', 'unnamed')
            
            # Check for labels
            if input_elem.get('id'):
                label = soup.find('label', attrs={'for': input_elem['id']})
                if label:
                    self.passed.append(f"✅ Input '{input_id}' has associated label")
                else:
                    # Check for aria-label or aria-labelledby
                    if input_elem.get('aria-label') or input_elem.get('aria-labelledby'):
                        self.passed.append(f"✅ Input '{input_id}' has ARIA label")
                    else:
                        self.issues.append(f"❌ Input '{input_id}' missing label or ARIA label")
            
            # Check for title attributes on form elements
            if input_elem.get('title'):
                self.passed.append(f"✅ Input '{input_id}' has title attribute")
            elif not input_elem.get('aria-label'):
                self.warnings.append(f"⚠️  Input '{input_id}' could benefit from title attribute")
    
    def test_buttons(self, html_content):
        """Test buttons for accessibility"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        buttons = soup.find_all('button')
        
        for button in buttons:
            button_id = button.get('id', 'unnamed')
            button_text = button.get_text(strip=True)
            
            # Check for accessible names
            if button_text:
                self.passed.append(f"✅ Button '{button_id}' has text content")
            elif button.get('aria-label'):
                self.passed.append(f"✅ Button '{button_id}' has aria-label")
            elif button.get('title'):
                self.passed.append(f"✅ Button '{button_id}' has title attribute")
            else:
                self.issues.append(f"❌ Button '{button_id}' missing accessible name")
            
            # Check for title attributes
            if button.get('title'):
                self.passed.append(f"✅ Button '{button_id}' has title attribute")
    
    def test_headings(self, html_content):
        """Test heading structure"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        
        if not headings:
            self.issues.append("❌ No headings found")
            return
        
        # Check for h1
        h1_count = len(soup.find_all('h1'))
        if h1_count == 1:
            self.passed.append("✅ Exactly one H1 heading")
        elif h1_count == 0:
            self.issues.append("❌ No H1 heading found")
        else:
            self.warnings.append(f"⚠️  Multiple H1 headings found ({h1_count})")
        
        # Check heading hierarchy
        prev_level = 0
        for heading in headings:
            level = int(heading.name[1])
            if level > prev_level + 1:
                self.warnings.append(f"⚠️  Heading level jump from H{prev_level} to H{level}")
            prev_level = level
        
        self.passed.append(f"✅ Found {len(headings)} headings with proper structure")
    
    def test_images(self, html_content):
        """Test images for accessibility"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        images = soup.find_all('img')
        
        for img in images:
            src = img.get('src', 'unknown')
            
            if img.get('alt') is not None:
                if img.get('alt').strip():
                    self.passed.append(f"✅ Image '{src}' has descriptive alt text")
                else:
                    self.passed.append(f"✅ Image '{src}' has empty alt (decorative)")
            else:
                self.issues.append(f"❌ Image '{src}' missing alt attribute")
    
    def test_aria_attributes(self, html_content):
        """Test ARIA attributes"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Check for ARIA landmarks
        landmarks = soup.find_all(attrs={'role': True})
        if landmarks:
            self.passed.append(f"✅ Found {len(landmarks)} ARIA landmarks")
        else:
            self.warnings.append("⚠️  No ARIA landmarks found")
        
        # Check for aria-live regions
        live_regions = soup.find_all(attrs={'aria-live': True})
        if live_regions:
            self.passed.append(f"✅ Found {len(live_regions)} ARIA live regions")
        
        # Check for aria-label usage
        aria_labels = soup.find_all(attrs={'aria-label': True})
        if aria_labels:
            self.passed.append(f"✅ Found {len(aria_labels)} elements with aria-label")
        
        # Check for aria-labelledby usage
        aria_labelledby = soup.find_all(attrs={'aria-labelledby': True})
        if aria_labelledby:
            self.passed.append(f"✅ Found {len(aria_labelledby)} elements with aria-labelledby")
    
    def test_semantic_html(self, html_content):
        """Test semantic HTML usage"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Check for semantic elements
        semantic_elements = ['header', 'nav', 'main', 'section', 'article', 'aside', 'footer']
        found_semantic = []
        
        for element in semantic_elements:
            if soup.find(element):
                found_semantic.append(element)
        
        if found_semantic:
            self.passed.append(f"✅ Using semantic HTML: {', '.join(found_semantic)}")
        else:
            self.warnings.append("⚠️  No semantic HTML elements found")
    
    def test_color_contrast(self, html_content):
        """Test for color contrast considerations"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Check for high contrast media query
        style_tags = soup.find_all('style')
        has_high_contrast = False
        
        for style in style_tags:
            if 'prefers-contrast: high' in style.get_text():
                has_high_contrast = True
                break
        
        if has_high_contrast:
            self.passed.append("✅ High contrast mode support detected")
        else:
            self.warnings.append("⚠️  Consider adding high contrast mode support")
        
        # Check for reduced motion support
        has_reduced_motion = False
        for style in style_tags:
            if 'prefers-reduced-motion' in style.get_text():
                has_reduced_motion = True
                break
        
        if has_reduced_motion:
            self.passed.append("✅ Reduced motion support detected")
        else:
            self.warnings.append("⚠️  Consider adding reduced motion support")
    
    def run_tests(self):
        """Run all accessibility tests"""
        print("🔍 Voice Assistant Web Interface - Accessibility Test")
        print("=" * 60)
        
        try:
            with self.app.test_client() as client:
                response = client.get('/')
                
                if response.status_code != 200:
                    print(f"❌ Failed to load page: HTTP {response.status_code}")
                    return
                
                html_content = response.get_data(as_text=True)
                
                # Run all tests
                self.test_html_structure(html_content)
                self.test_form_elements(html_content)
                self.test_buttons(html_content)
                self.test_headings(html_content)
                self.test_images(html_content)
                self.test_aria_attributes(html_content)
                self.test_semantic_html(html_content)
                self.test_color_contrast(html_content)
                
                # Display results
                self.display_results()
                
        except Exception as e:
            print(f"❌ Error running accessibility tests: {e}")
    
    def display_results(self):
        """Display test results"""
        print(f"\n📊 Accessibility Test Results")
        print("=" * 60)
        
        total_tests = len(self.passed) + len(self.warnings) + len(self.issues)
        
        print(f"✅ Passed: {len(self.passed)}")
        print(f"⚠️  Warnings: {len(self.warnings)}")
        print(f"❌ Issues: {len(self.issues)}")
        print(f"📈 Total: {total_tests}")
        
        if self.passed:
            print(f"\n✅ PASSED TESTS:")
            for item in self.passed:
                print(f"   {item}")
        
        if self.warnings:
            print(f"\n⚠️  WARNINGS (Recommendations):")
            for item in self.warnings:
                print(f"   {item}")
        
        if self.issues:
            print(f"\n❌ ISSUES (Must Fix):")
            for item in self.issues:
                print(f"   {item}")
        
        # Overall score
        score = (len(self.passed) / total_tests) * 100 if total_tests > 0 else 0
        
        print(f"\n🎯 Accessibility Score: {score:.1f}%")
        
        if score >= 90:
            print("🎉 Excellent accessibility! Your interface is very accessible.")
        elif score >= 75:
            print("👍 Good accessibility! Minor improvements recommended.")
        elif score >= 60:
            print("⚠️  Fair accessibility. Several improvements needed.")
        else:
            print("❌ Poor accessibility. Significant improvements required.")
        
        print(f"\n💡 Recommendations:")
        print("   • Fix all critical issues (❌)")
        print("   • Address warnings for better user experience (⚠️)")
        print("   • Test with screen readers")
        print("   • Test keyboard navigation")
        print("   • Validate with WAVE or axe accessibility tools")

def main():
    """Run accessibility tests"""
    tester = AccessibilityTester()
    tester.run_tests()

if __name__ == "__main__":
    main()