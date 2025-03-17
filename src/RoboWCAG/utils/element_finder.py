#!/usr/bin/env python3
"""
element_finder.py - Utility module for finding and filtering HTML elements for WCAG testing

This module provides helper functions to locate and analyze HTML elements
in web pages using BeautifulSoup. It's designed to be used by all WCAG
checker modules to ensure consistent element selection and analysis.
"""

import re
import logging
from typing import List, Dict, Any, Optional, Union, Callable, Tuple, Set
from bs4 import BeautifulSoup, Tag

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def find_interactive_elements(soup: BeautifulSoup) -> List[Tag]:
    """
    Find all potentially interactive elements in the HTML document.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of interactive elements
    """
    # Elements that are natively interactive
    native_interactive = soup.select(
        'a[href], button, input:not([type="hidden"]), select, textarea, '
        'details, audio[controls], video[controls], [contenteditable="true"], '
        'summary, [tabindex]:not([tabindex="-1"])'
    )
    
    # Elements with interactive ARIA roles
    aria_interactive = soup.select(
        '[role="button"], [role="link"], [role="checkbox"], [role="menuitem"], '
        '[role="option"], [role="radio"], [role="switch"], [role="tab"], '
        '[role="textbox"], [role="searchbox"], [role="combobox"], [role="slider"], '
        '[role="spinbutton"]'
    )
    
    # Elements with click/keyboard handlers
    handler_elements = soup.select(
        '[onclick], [onkeydown], [onkeyup], [onkeypress], [onmousedown], '
        '[onmouseup], [ondblclick]'
    )
    
    # Combine all interactive elements and remove duplicates
    all_interactive = list(set(native_interactive + aria_interactive + handler_elements))
    
    return all_interactive

def find_focusable_elements(soup: BeautifulSoup) -> List[Tag]:
    """
    Find all focusable elements in the HTML document.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of focusable elements
    """
    # All natively focusable elements
    focusable_elements = soup.select(
        'a[href], button, input:not([type="hidden"]), select, textarea, '
        '[contenteditable="true"], [tabindex]:not([tabindex="-1"])'
    )
    
    return focusable_elements

def find_form_controls(soup: BeautifulSoup) -> List[Tag]:
    """
    Find all form control elements in the HTML document.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of form control elements
    """
    form_controls = soup.select(
        'input:not([type="hidden"]), select, textarea, button, '
        '[role="checkbox"], [role="radio"], [role="textbox"], [role="combobox"], '
        '[role="slider"], [role="spinbutton"], [role="switch"]'
    )
    
    return form_controls

def find_unlabeled_form_controls(soup: BeautifulSoup) -> List[Dict[str, Any]]:
    """
    Find form controls without proper accessible labels.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of dictionaries with unlabeled form controls and details
    """
    unlabeled_controls = []
    
    # Find all form controls
    form_controls = find_form_controls(soup)
    
    for control in form_controls:
        # Skip submit/reset/button types as they have implicit labels
        if control.name == 'input' and control.get('type', '').lower() in ['submit', 'reset', 'button', 'image']:
            continue
        
        # Check for labeling methods
        is_labeled = False
        
        # Method 1: Associated label element via 'for' attribute
        if control.get('id'):
            label = soup.find('label', attrs={'for': control['id']})
            if label and label.get_text().strip():
                is_labeled = True
        
        # Method 2: Control within label element
        if not is_labeled:
            parent_label = control.find_parent('label')
            if parent_label and parent_label.get_text().strip():
                is_labeled = True
        
        # Method 3: aria-labelledby
        if not is_labeled and control.get('aria-labelledby'):
            label_ids = control['aria-labelledby'].split()
            for label_id in label_ids:
                labeling_element = soup.find(id=label_id)
                if labeling_element and labeling_element.get_text().strip():
                    is_labeled = True
                    break
        
        # Method 4: aria-label attribute
        if not is_labeled and control.get('aria-label') and control['aria-label'].strip():
            is_labeled = True
        
        # Method 5: title attribute
        if not is_labeled and control.get('title') and control['title'].strip():
            is_labeled = True
        
        # Method 6: placeholder (not sufficient for WCAG AA but helps in some cases)
        has_placeholder = control.get('placeholder') and control['placeholder'].strip()
        
        if not is_labeled:
            unlabeled_controls.append({
                'element': control,
                'element_type': control.name,
                'element_attrs': control.attrs,
                'has_placeholder': has_placeholder
            })
    
    return unlabeled_controls

def find_structure_elements(soup: BeautifulSoup) -> Dict[str, List[Tag]]:
    """
    Find all structural elements in the document.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        Dictionary of structural elements by type
    """
    structure = {
        'sections': soup.find_all('section'),
        'articles': soup.find_all('article'),
        'asides': soup.find_all('aside'),
        'headers': soup.find_all('header'),
        'footers': soup.find_all('footer'),
        'navs': soup.find_all('nav'),
        'mains': soup.find_all('main'),
        'regions': soup.find_all(attrs={'role': 'region'}),
        'groups': soup.find_all(['div', 'span'], attrs={'role': 'group'}),
        'list_groups': soup.find_all(['ul', 'ol', 'dl']),
        'figures': soup.find_all('figure'),
        'blockquotes': soup.find_all('blockquote')
    }
    
    return structure

def find_images(soup: BeautifulSoup, include_background: bool = False) -> List[Dict[str, Any]]:
    """
    Find all images in the HTML document with their accessibility properties.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        include_background: Whether to include elements with background images
        
    Returns:
        List of dictionaries with image elements and their accessibility properties
    """
    images = []
    
    # Find <img> elements
    for img in soup.find_all('img'):
        images.append({
            'element': img,
            'element_type': 'img',
            'alt_text': img.get('alt', None),
            'has_alt': img.has_attr('alt'),
            'aria_hidden': img.get('aria-hidden') == 'true',
            'role': img.get('role', None),
            'is_decorative': img.has_attr('alt') and img['alt'] == '',
            'src': img.get('src', ''),
            'parent_link': img.find_parent('a') is not None
        })
    
    # Find SVG images
    for svg in soup.find_all('svg'):
        images.append({
            'element': svg,
            'element_type': 'svg',
            'has_title': svg.find('title') is not None,
            'title_text': svg.find('title').get_text() if svg.find('title') else None,
            'has_desc': svg.find('desc') is not None,
            'desc_text': svg.find('desc').get_text() if svg.find('desc') else None,
            'aria_label': svg.get('aria-label', None),
            'aria_labelledby': svg.get('aria-labelledby', None),
            'aria_hidden': svg.get('aria-hidden') == 'true',
            'role': svg.get('role', None)
        })
    
    # Find <canvas> elements
    for canvas in soup.find_all('canvas'):
        fallback_content = canvas.get_text().strip()
        images.append({
            'element': canvas,
            'element_type': 'canvas',
            'has_fallback': bool(fallback_content),
            'fallback_content': fallback_content,
            'aria_label': canvas.get('aria-label', None),
            'aria_labelledby': canvas.get('aria-labelledby', None),
            'aria_hidden': canvas.get('aria-hidden') == 'true',
            'role': canvas.get('role', None)
        })
    
    # Find background images if requested
    if include_background:
        # Look for inline styles with background-image
        for elem in soup.select('[style*="background-image"]'):
            images.append({
                'element': elem,
                'element_type': 'background',
                'style': elem.get('style', ''),
                'aria_label': elem.get('aria-label', None),
                'aria_labelledby': elem.get('aria-labelledby', None),
                'aria_hidden': elem.get('aria-hidden') == 'true',
                'role': elem.get('role', None),
                'is_presentational': elem.get('role') == 'presentation' or elem.get('aria-hidden') == 'true'
            })
    
    return images

def find_headings(soup: BeautifulSoup) -> List[Dict[str, Any]]:
    """
    Find all heading elements and analyze their structure.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of dictionaries with heading elements and their properties
    """
    headings = []
    
    # Find HTML heading elements (h1-h6)
    for i in range(1, 7):
        for heading in soup.find_all(f'h{i}'):
            headings.append({
                'element': heading,
                'element_type': f'h{i}',
                'level': i,
                'text': heading.get_text().strip(),
                'is_empty': len(heading.get_text().strip()) == 0,
                'has_nested_interactive': bool(heading.find(['a', 'button', 'input'])),
                'parent_section': heading.find_parent('section') is not None
            })
    
    # Find elements with role="heading"
    for aria_heading in soup.find_all(attrs={'role': 'heading'}):
        # Get aria-level attribute or default to 2
        level = int(aria_heading.get('aria-level', 2))
        headings.append({
            'element': aria_heading,
            'element_type': 'aria-heading',
            'level': level,
            'text': aria_heading.get_text().strip(),
            'is_empty': len(aria_heading.get_text().strip()) == 0,
            'has_nested_interactive': bool(aria_heading.find(['a', 'button', 'input'])),
            'parent_section': aria_heading.find_parent('section') is not None
        })
    
    return headings

def find_heading_hierarchy_issues(headings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Analyze heading hierarchy for proper structure.
    
    Args:
        headings: List of headings from find_headings()
        
    Returns:
        List of hierarchy issues
    """
    # Sort headings by their document order
    sorted_headings = sorted(headings, key=lambda h: str(h['element']))
    
    issues = []
    
    # Check for missing h1
    has_h1 = any(h['level'] == 1 for h in sorted_headings)
    if not has_h1 and sorted_headings:
        issues.append({
            'issue_type': 'missing_h1',
            'description': 'Document does not start with an h1 element',
            'position': 'document_start'
        })
    
    # Check for skipped levels
    if len(sorted_headings) > 1:
        for i in range(1, len(sorted_headings)):
            prev_level = sorted_headings[i-1]['level']
            curr_level = sorted_headings[i]['level']
            
            # Skipping heading levels (e.g., h1 to h3, skipping h2)
            if curr_level > prev_level + 1:
                issues.append({
                    'issue_type': 'skipped_level',
                    'description': f'Heading level skipped from {sorted_headings[i-1]["element_type"]} to {sorted_headings[i]["element_type"]}',
                    'elements': (sorted_headings[i-1]['element'], sorted_headings[i]['element']),
                    'position': i
                })
    
    # Check for empty headings
    for idx, heading in enumerate(sorted_headings):
        if heading['is_empty']:
            issues.append({
                'issue_type': 'empty_heading',
                'description': f'Empty {heading["element_type"]} element',
                'element': heading['element'],
                'position': idx
            })
    
    return issues

def find_landmarks(soup: BeautifulSoup) -> List[Dict[str, Any]]:
    """
    Find all landmark regions in the document.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of dictionaries with landmark elements and their properties
    """
    landmarks = []
    
    # HTML5 landmark elements
    html5_landmarks = {
        'header': 'banner',
        'nav': 'navigation',
        'main': 'main',
        'aside': 'complementary',
        'footer': 'contentinfo',
        'section': 'region',
        'article': 'article',
        'form': 'form'
    }
    
    # Find HTML5 landmark elements
    for element_name, role in html5_landmarks.items():
        for element in soup.find_all(element_name):
            # Override with explicit role if present
            landmark_role = element.get('role', role)
            
            # Special case for section and form - they need accessible names to be landmarks
            if element_name in ['section', 'form'] and not (
                element.get('aria-label') or
                element.get('aria-labelledby') or
                element.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            ):
                continue
                
            landmarks.append({
                'element': element,
                'element_type': element_name,
                'role': landmark_role,
                'aria_label': element.get('aria-label'),
                'aria_labelledby': element.get('aria-labelledby'),
                'has_heading': bool(element.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']))
            })
    
    # Find elements with explicit landmark roles
    landmark_roles = [
        'banner', 'complementary', 'contentinfo', 'form', 'main',
        'navigation', 'region', 'search', 'application'
    ]
    
    for role in landmark_roles:
        for element in soup.find_all(attrs={'role': role}):
            # Skip if we already found this element as an HTML5 landmark
            if any(landmark['element'] == element for landmark in landmarks):
                continue
                
            # For role="region" and role="form", ensure it has an accessible name
            if role in ['region', 'form'] and not (
                element.get('aria-label') or
                element.get('aria-labelledby') or
                element.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            ):
                continue
                
            landmarks.append({
                'element': element,
                'element_type': element.name,
                'role': role,
                'aria_label': element.get('aria-label'),
                'aria_labelledby': element.get('aria-labelledby'),
                'has_heading': bool(element.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']))
            })
    
    return landmarks

def find_links(soup: BeautifulSoup) -> List[Dict[str, Any]]:
    """
    Find all links in the document and analyze their accessibility properties.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of dictionaries with link elements and their properties
    """
    links = []
    
    # Find <a> elements with href
    for link in soup.find_all('a', href=True):
        # Get link text, trimming whitespace
        link_text = link.get_text().strip()
        
        # Check if link has an image
        has_img = bool(link.find('img'))
        img_alt = link.find('img').get('alt', '') if has_img else None
        
        # Check for aria attributes
        aria_label = link.get('aria-label', None)
        aria_labelledby = link.get('aria-labelledby', None)
        
        # Check if link opens in new window
        opens_new_window = link.get('target') == '_blank'
        has_new_window_warning = (
            'new window' in link_text.lower() or
            'new tab' in link_text.lower() or
            bool(link.find(string=re.compile(r'new (window|tab)', re.I)))
        )
        
        # Check for title attribute
        title = link.get('title', None)
        
        # Determine if link has accessible text
        has_accessible_text = bool(
            link_text or
            (has_img and img_alt) or
            aria_label or
            aria_labelledby
        )
        
        # Determine if link text is meaningful
        is_meaningful = False
        if link_text:
            is_meaningful = not any(term == link_text.lower() for term in [
                'click here', 'click', 'here', 'more', 'read more', 'details',
                'link', 'this', 'this link', 'go', 'go to', 'view'
            ])
            # Check if link text is just a URL
            if not is_meaningful and (
                link_text.startswith('http://') or
                link_text.startswith('https://') or
                link_text.startswith('www.')
            ):
                is_meaningful = False
        
        links.append({
            'element': link,
            'href': link['href'],
            'text': link_text,
            'has_img': has_img,
            'img_alt': img_alt,
            'aria_label': aria_label,
            'aria_labelledby': aria_labelledby,
            'title': title,
            'opens_new_window': opens_new_window,
            'has_new_window_warning': has_new_window_warning,
            'has_accessible_text': has_accessible_text,
            'is_meaningful': is_meaningful,
            'is_empty': not link_text and not has_img,
            'is_skip_link': (
                link['href'].startswith('#') and
                ('skip' in link_text.lower() or 'jump' in link_text.lower())
            )
        })
    
    # Find elements with role="link"
    for aria_link in soup.find_all(attrs={'role': 'link'}):
        # Skip if it's already an <a> element (would be in the list above)
        if aria_link.name == 'a':
            continue
            
        link_text = aria_link.get_text().strip()
        aria_label = aria_link.get('aria-label', None)
        aria_labelledby = aria_link.get('aria-labelledby', None)
        
        has_accessible_text = bool(link_text or aria_label or aria_labelledby)
        
        # Determine if link text is meaningful
        is_meaningful = False
        if link_text:
            is_meaningful = not any(term == link_text.lower() for term in [
                'click here', 'click', 'here', 'more', 'read more', 'details',
                'link', 'this', 'this link', 'go', 'go to', 'view'
            ])
        
        links.append({
            'element': aria_link,
            'href': aria_link.get('href', '#'), # Might be missing, would use JS
            'text': link_text,
            'has_img': bool(aria_link.find('img')),
            'img_alt': aria_link.find('img').get('alt', '') if aria_link.find('img') else None,
            'aria_label': aria_label,
            'aria_labelledby': aria_labelledby,
            'title': aria_link.get('title', None),
            'opens_new_window': False, # Can't tell without JS evaluation
            'has_new_window_warning': (
                'new window' in link_text.lower() or
                'new tab' in link_text.lower()
            ),
            'has_accessible_text': has_accessible_text,
            'is_meaningful': is_meaningful,
            'is_empty': not link_text and not aria_link.find('img'),
            'is_skip_link': False,
            'is_aria_link': True
        })
    
    return links

def find_tables(soup: BeautifulSoup) -> List[Dict[str, Any]]:
    """
    Find all tables in the document and analyze their structure for accessibility.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of dictionaries with table elements and their properties
    """
    tables = []
    
    for table in soup.find_all('table'):
        # Find table elements
        caption = table.find('caption')
        headers = table.find_all('th')
        header_row = table.find('thead')
        body = table.find('tbody')
        footers = table.find('tfoot')
        
        # Check for scope attributes on th elements
        headers_with_scope = [th for th in headers if th.has_attr('scope')]
        
        # Check for id attributes on th elements (for headers/id association)
        headers_with_id = [th for th in headers if th.has_attr('id')]
        
        # Check for cells with headers attribute
        cells_with_headers_attr = table.find_all('td', attrs={'headers': True})
        
        # Analyze table structure
        tables.append({
            'element': table,
            'has_caption': caption is not None,
            'caption_text': caption.get_text().strip() if caption else None,
            'has_headers': len(headers) > 0,
            'header_count': len(headers),
            'has_scope_attr': len(headers_with_scope) > 0,
            'scope_attr_count': len(headers_with_scope),
            'has_thead': header_row is not None,
            'has_tbody': body is not None,
            'has_tfoot': footers is not None,
            'has_header_ids': len(headers_with_id) > 0,
            'has_cells_with_headers_attr': len(cells_with_headers_attr) > 0,
            'used_for_layout': (
                table.get('role') == 'presentation' or
                table.get('role') == 'none'
            ),
            'has_summary': table.has_attr('summary'),
            'summary_text': table.get('summary', None),
            'aria_label': table.get('aria-label', None),
            'aria_labelledby': table.get('aria-labelledby', None),
            'aria_describedby': table.get('aria-describedby', None)
        })
    
    return tables

def find_iframes(soup: BeautifulSoup) -> List[Dict[str, Any]]:
    """
    Find all iframes in the document and analyze their accessibility properties.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of dictionaries with iframe elements and their properties
    """
    iframes = []
    
    for iframe in soup.find_all('iframe'):
        iframes.append({
            'element': iframe,
            'title': iframe.get('title', None),
            'has_title': iframe.has_attr('title') and bool(iframe['title'].strip()),
            'src': iframe.get('src', None),
            'aria_label': iframe.get('aria-label', None),
            'aria_labelledby': iframe.get('aria-labelledby', None),
            'is_hidden': iframe.get('aria-hidden') == 'true',
            'is_presentation': iframe.get('role') == 'presentation' or iframe.get('role') == 'none'
        })
    
    return iframes

def find_elements_with_attribute(soup: BeautifulSoup, attribute_name: str, 
                                attribute_value: Optional[str] = None) -> List[Tag]:
    """
    Find all elements with a specific attribute, optionally matching a value.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        attribute_name: Name of the attribute to search for
        attribute_value: Optional specific value to match
        
    Returns:
        List of matching elements
    """
    if attribute_value is not None:
        # Find elements with specific attribute value
        elements = soup.find_all(attrs={attribute_name: attribute_value})
    else:
        # Find elements with the attribute regardless of value
        elements = soup.find_all(lambda tag: tag.has_attr(attribute_name))
    
    return elements

def find_elements_with_style_property(soup: BeautifulSoup, property_name: str, 
                                     property_value: Optional[str] = None) -> List[Tag]:
    """
    Find all elements with a specific CSS style property in inline styles.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        property_name: Name of the CSS property to search for
        property_value: Optional specific value to match
        
    Returns:
        List of matching elements
    """
    matching_elements = []
    
    # Find all elements with style attribute
    elements_with_style = soup.find_all(attrs={'style': True})
    
    for element in elements_with_style:
        style_attr = element['style']
        
        # Check if property exists in style attribute
        if property_name in style_attr:
            # Extract the property value using regex
            pattern = re.compile(fr'{property_name}\s*:\s*([^;]+)')
            match = pattern.search(style_attr)
            
            if match:
                found_value = match.group(1).strip()
                
                # If no specific value is required or the value matches
                if property_value is None or found_value == property_value:
                    matching_elements.append(element)
    
    return matching_elements

def get_tabindex_order(soup: BeautifulSoup) -> List[Dict[str, Any]]:
    """
    Get all elements with tabindex in document order, with their tabindex values.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of elements with tabindex, sorted by tabindex value
    """
    elements_with_tabindex = []
    
    # Find all elements with tabindex attribute
    for element in soup.find_all(attrs={'tabindex': True}):
        try:
            tabindex_value = int(element['tabindex'])
            elements_with_tabindex.append({
                'element': element,
                'tabindex': tabindex_value,
                'element_type': element.name,
                'is_interactive': element.name in ['a', 'button', 'input', 'select', 'textarea'],
                'is_visible': not element.has_attr('hidden') and not (element.has_attr('style') and 'display:none' in element['style'])
            })
        except ValueError:
            # Skip if tabindex is not a valid integer
            pass
    
    # Sort by tabindex value (negative, 0, positive)
    def tabindex_sort_key(item):
        # Elements with tabindex=0 should be in document order (assign large number for initial sort)
        if item['tabindex'] == 0:
            return (1, 1000)  # Will be sorted after negative, before positive
        # Elements with negative tabindex are not in tab order
        elif item['tabindex'] < 0:
            return (0, item['tabindex'])  # Sort by tabindex value within negative group
        # Elements with positive tabindex should be sorted by their value
        else:
            return (2, item['tabindex'])
    
    # Sort by tabindex first, then document order
    return sorted(elements_with_tabindex, key=tabindex_sort_key)

def find_skip_links(soup: BeautifulSoup) -> List[Dict[str, Any]]:
    """
    Find all skip navigation links in the document.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of skip navigation links with their properties
    """
    skip_links = []
    
    # Look for links with skip-related text
    skip_link_patterns = [
        r'skip\s+to\s+content', 
        r'skip\s+to\s+main', 
        r'skip\s+navigation', 
        r'skip\s+to\s+navigation',
        r'skip\s+to\s+search',
        r'jump\s+to\s+content',
        r'jump\s+to\s+main'
    ]
    
    for link in soup.find_all('a', href=True):
        link_text = link.get_text().strip().lower()
        
        is_skip_link = False
        for pattern in skip_link_patterns:
            if re.search(pattern, link_text, re.IGNORECASE):
                is_skip_link = True
                break
                
        # Check if it's a fragment link (starts with #)
        is_fragment = link['href'].startswith('#')
        
        if is_skip_link or (is_fragment and link_text and len(link_text) < 30):
            # Check if target exists
            target_id = link['href'][1:] if is_fragment else None
            target_exists = target_id and soup.find(id=target_id) is not None
            
            # Check visibility (might be visible on focus only)
            has_off_screen_style = False
            if link.has_attr('style'):
                style = link['style'].lower()
                has_off_screen_style = any(prop in style for prop in [
                    'position:absolute', 'position: absolute',
                    'left:-', 'top:-', 'transform:translate'
                ])
            
            skip_links.append({
                'element': link,
                'text': link_text,
                'href': link['href'],
                'is_fragment': is_fragment,
                'target_exists': target_exists,
                'has_off_screen_style': has_off_screen_style,
                'is_first_link': link == soup.find('a', href=True)
            })
    
    return skip_links

def find_color_contrast_elements(soup: BeautifulSoup) -> Dict[str, List[Dict[str, Any]]]:
    """
    Find elements that need color contrast analysis.
    Note: Actual contrast calculation requires rendered page analysis.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        Dictionary of text elements, grouped by element type
    """
    # This is just identification of elements to check
    # Actual contrast calculation would require a browser render engine
    
    text_elements = {
        'normal_text': [],
        'large_text': [],
        'ui_components': []
    }
    
    # Find interactive UI components
    for element in find_interactive_elements(soup):
        if element.name not in ['a', 'button', 'input', 'select']:
            continue
            
        # Skip hidden elements
        if (element.has_attr('hidden') or 
            (element.has_attr('style') and 'display:none' in element['style']) or
            (element.has_attr('aria-hidden') and element['aria-hidden'] == 'true')):
            continue
            
        text_elements['ui_components'].append({
            'element': element,
            'element_type': element.name,
            'text': element.get_text().strip(),
            'inline_style': element.get('style', ''),
            'state': 'default'  # Could also check for :hover, :focus, etc. with browser rendering
        })
    
    # Find text elements (paragraphs, headings, lists, etc.)
    for tag_name in ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'td', 'th', 'div', 'span', 'label']:
        for element in soup.find_all(tag_name):
            # Skip empty elements or those with only whitespace
            if not element.get_text().strip():
                continue
                
            # Skip elements that are hidden
            if (element.has_attr('hidden') or 
                (element.has_attr('style') and 'display:none' in element['style']) or
                (element.has_attr('aria-hidden') and element['aria-hidden'] == 'true')):
                continue
            
            # Determine if large text
            is_large = False
            if tag_name in ['h1', 'h2']:
                is_large = True
            elif element.has_attr('style'):
                # Check for font-size in inline style
                if 'font-size' in element['style']:
                    size_match = re.search(r'font-size\s*:\s*(\d+)(px|pt|em|rem)', element['style'])
                    if size_match:
                        size = float(size_match.group(1))
                        unit = size_match.group(2)
                        # Consider large text based on WCAG definition
                        if (unit == 'px' and size >= 18) or (unit == 'pt' and size >= 14):
                            is_large = True
            
            # Add to appropriate category
            if is_large:
                text_elements['large_text'].append({
                    'element': element,
                    'text': element.get_text().strip(),
                    'inline_style': element.get('style', ''),
                    'parent_styles': [parent.get('style', '') for parent in element.parents if parent.has_attr('style')]
                })
            else:
                text_elements['normal_text'].append({
                    'element': element,
                    'text': element.get_text().strip(),
                    'inline_style': element.get('style', ''),
                    'parent_styles': [parent.get('style', '') for parent in element.parents if parent.has_attr('style')]
                })