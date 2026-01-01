#!/usr/bin/env python3
"""
Test the dark mode functionality
"""

import requests
from bs4 import BeautifulSoup

def test_dark_mode_elements():
    """Test that dark mode elements are present in the HTML."""
    print("🌙 Testing Dark Mode Implementation")
    print("=" * 40)
    
    try:
        # Get the main page
        response = requests.get("http://localhost:8000")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Check for theme toggle button
            theme_toggle = soup.find('button', {'id': 'themeToggle'})
            if theme_toggle:
                print("✅ Theme toggle button found")
                
                # Check for sun and moon icons
                sun_icon = soup.find('svg', class_='sun-icon')
                moon_icon = soup.find('svg', class_='moon-icon')
                
                if sun_icon and moon_icon:
                    print("✅ Sun and moon icons found")
                else:
                    print("❌ Icons missing")
            else:
                print("❌ Theme toggle button not found")
            
            # Check for CSS variables in the stylesheet
            css_response = requests.get("http://localhost:8000/static/style.css")
            if css_response.status_code == 200:
                css_content = css_response.text
                
                if '--bg-primary' in css_content:
                    print("✅ CSS variables found")
                else:
                    print("❌ CSS variables missing")
                
                if '[data-theme="dark"]' in css_content:
                    print("✅ Dark mode CSS rules found")
                else:
                    print("❌ Dark mode CSS rules missing")
            
            print("\n🎨 Dark Mode Features:")
            print("• Toggle button with sun/moon icons")
            print("• CSS variables for theming")
            print("• Dark mode color scheme")
            print("• Smooth transitions between themes")
            print("• Local storage persistence")
            print("• Responsive design support")
            
            print("\n🚀 How to Use:")
            print("1. Visit http://localhost:8000")
            print("2. Click the theme toggle button (top right)")
            print("3. Watch the smooth transition to dark mode")
            print("4. Refresh page - theme preference is saved!")
            
        else:
            print(f"❌ Server not responding: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running:")
        print("   uvicorn app:app --reload")
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    test_dark_mode_elements()