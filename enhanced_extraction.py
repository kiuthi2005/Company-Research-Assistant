"""
Enhanced Information Extraction - Accurate CEO, Revenue, and Company Details
"""

import re
from typing import Dict, List, Optional
from agent import ResearchSource


def extract_ceo_name(sources: List[ResearchSource], company_name: str) -> Optional[str]:
    """Extract CEO name with high accuracy"""
    all_text = " ".join([s.raw_text[:5000] + " " + s.summary for s in sources])
    
    # Multiple patterns to find CEO - more comprehensive
    ceo_patterns = [
        # Pattern 1: "CEO: John Smith" or "CEO John Smith"
        r'(?:CEO|Chief Executive Officer)[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
        # Pattern 2: "John Smith, CEO" or "John Smith is the CEO"
        r'([A-Z][a-z]+\s+[A-Z][a-z]+)[,\s]+(?:is\s+)?(?:the\s+)?(?:CEO|Chief Executive Officer)',
        # Pattern 3: "led by CEO John Smith"
        r'led\s+by\s+(?:CEO\s+)?([A-Z][a-z]+\s+[A-Z][a-z]+)',
        # Pattern 4: "CEO and founder John Smith"
        r'(?:CEO|Chief Executive Officer)\s+(?:and\s+founder\s+)?([A-Z][a-z]+\s+[A-Z][a-z]+)',
        # Pattern 5: "John Smith serves as CEO"
        r'([A-Z][a-z]+\s+[A-Z][a-z]+)\s+serves?\s+as\s+(?:the\s+)?(?:CEO|Chief Executive Officer)',
        # Pattern 6: "under CEO John Smith" or "with CEO John Smith"
        r'(?:under|with)\s+(?:CEO\s+)?([A-Z][a-z]+\s+[A-Z][a-z]+)',
        # Pattern 7: "John Smith (CEO)" or "John Smith, CEO of"
        r'([A-Z][a-z]+\s+[A-Z][a-z]+)\s*[\(,]\s*(?:CEO|Chief Executive Officer)',
        # Pattern 8: Look in sentences containing "CEO"
        r'([A-Z][a-z]+\s+[A-Z][a-z]+)(?:\s+[A-Z][a-z]+)?(?:\s+[A-Z][a-z]+)?[^.]{0,50}(?:CEO|Chief Executive Officer)',
    ]
    
    found_names = []
    
    for pattern in ceo_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        for match in matches:
            if isinstance(match, tuple):
                name = match[0].strip() if match[0] else None
            else:
                name = match.strip()
            
            if name and len(name.split()) >= 2:
                # Filter out common false positives
                name_lower = name.lower()
                company_lower = company_name.lower()
                
                # Skip if it's the company name or common words
                if (name_lower != company_lower and 
                    name_lower not in ['the company', 'the business', 'the organization'] and
                    not any(word in name_lower for word in ['inc', 'corp', 'ltd', 'llc', 'company'])):
                    
                    # Check if it's a real name (has at least first and last name)
                    parts = name.split()
                    if len(parts) >= 2:
                        # Check if first two parts start with capital letters
                        if all(part and part[0].isupper() for part in parts[:2]):
                            # Additional validation: names usually don't have numbers
                            if not any(char.isdigit() for char in name):
                                found_names.append(name)
    
    # Return the most common name found (likely the CEO)
    if found_names:
        from collections import Counter
        name_counts = Counter(found_names)
        most_common = name_counts.most_common(1)[0][0]
        return most_common
    
    return None


def extract_revenue(sources: List[ResearchSource]) -> Optional[str]:
    """Extract revenue with better accuracy"""
    all_text = " ".join([s.raw_text[:3000] + " " + s.summary for s in sources])
    all_text_lower = all_text.lower()
    
    # Enhanced revenue patterns
    revenue_patterns = [
        # Pattern 1: "$50 billion" or "$50B"
        r'\$([\d,]+\.?\d*)\s*(?:billion|B)(?:\s+in\s+revenue)?',
        # Pattern 2: "revenue of $50 billion"
        r'revenue\s+(?:of\s+)?\$?([\d,]+\.?\d*)\s*(?:billion|B)',
        # Pattern 3: "$50 million" or "$50M"
        r'\$([\d,]+\.?\d*)\s*(?:million|M)(?:\s+in\s+revenue)?',
        # Pattern 4: "revenue of $50 million"
        r'revenue\s+(?:of\s+)?\$?([\d,]+\.?\d*)\s*(?:million|M)',
        # Pattern 5: "annual revenue: $50B"
        r'annual\s+revenue[:\s]+\$?([\d,]+\.?\d*)\s*(?:billion|B|million|M)',
    ]
    
    for pattern in revenue_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        if matches:
            value = matches[0].replace(',', '')
            # Determine if billion or million
            if 'billion' in all_text_lower or 'B' in str(matches[0]):
                return f"${value}B"
            elif 'million' in all_text_lower or 'M' in str(matches[0]):
                # Convert to billions if > 1000M
                try:
                    num = float(value)
                    if num >= 1000:
                        return f"${num/1000:.1f}B"
                    else:
                        return f"${value}M"
                except:
                    return f"${value}M"
    
    return None


def extract_competitors(sources: List[ResearchSource], company_name: str) -> List[str]:
    """Extract competitor names accurately"""
    all_text = " ".join([s.raw_text[:5000] + " " + s.summary for s in sources])
    company_lower = company_name.lower()
    
    competitors = []
    known_competitors = {
        'microsoft': ['Apple', 'Google', 'Amazon', 'Oracle', 'IBM', 'Salesforce', 'Adobe'],
        'google': ['Microsoft', 'Apple', 'Amazon', 'Meta', 'Facebook', 'Twitter'],
        'apple': ['Microsoft', 'Google', 'Samsung', 'Amazon', 'Dell', 'HP'],
        'amazon': ['Microsoft', 'Google', 'Apple', 'Walmart', 'Alibaba', 'eBay'],
        'meta': ['Google', 'Microsoft', 'Twitter', 'Snapchat', 'TikTok', 'LinkedIn'],
        'facebook': ['Google', 'Microsoft', 'Twitter', 'Snapchat', 'TikTok'],
    }
    
    # Check known competitors first
    for key, comps in known_competitors.items():
        if key in company_lower:
            competitors.extend(comps)
    
    # Pattern 1: "competitors include X, Y, Z"
    competitor_patterns = [
        r'competitors?\s+(?:include|are|such\s+as)[:\s]+([^\.]+)',
        r'competes?\s+with[:\s]+([^\.]+)',
        r'rivals?\s+(?:include|are)[:\s]+([^\.]+)',
        r'competition\s+from[:\s]+([^\.]+)',
        r'facing\s+competition\s+from[:\s]+([^\.]+)',
    ]
    
    for pattern in competitor_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        for match in matches:
            # Split by common delimiters
            companies = re.split(r'[,;]\s+and\s+|\s+and\s+|[,;]\s*', match)
            for comp in companies:
                comp = comp.strip()
                # Extract company names (capitalized words, 2+ words)
                comp_matches = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b', comp)
                for comp_name in comp_matches:
                    comp_lower = comp_name.lower()
                    # Filter out company name and common words
                    if (comp_lower != company_lower and 
                        len(comp_name) > 3 and
                        comp_lower not in ['the company', 'the business', 'other companies', 'various companies'] and
                        not any(word in comp_lower for word in ['inc', 'corp', 'ltd', 'llc', 'company', 'corporation'])):
                        competitors.append(comp_name)
    
    # Also look for common tech companies mentioned together
    tech_companies = ['Apple', 'Google', 'Microsoft', 'Amazon', 'Meta', 'IBM', 'Oracle', 'Salesforce', 'Adobe', 'Samsung', 'Intel', 'Nvidia']
    for tech_comp in tech_companies:
        if tech_comp.lower() != company_lower and tech_comp in all_text:
            # Check if mentioned in competitive context
            context = all_text[max(0, all_text.find(tech_comp)-50):all_text.find(tech_comp)+50].lower()
            if any(word in context for word in ['competitor', 'rival', 'competes', 'competition', 'vs', 'versus']):
                if tech_comp not in competitors:
                    competitors.append(tech_comp)
    
    # Remove duplicates and limit
    competitors = list(dict.fromkeys(competitors))[:8]
    return competitors if competitors else []


def extract_employees(sources: List[ResearchSource]) -> Optional[str]:
    """Extract employee count accurately"""
    all_text = " ".join([s.raw_text[:5000] + " " + s.summary for s in sources])
    
    employee_patterns = [
        r'([\d,]+)\s+employees?',
        r'employs?\s+([\d,]+)\s+(?:people|employees?|staff)',
        r'workforce\s+of\s+([\d,]+)',
        r'([\d,]+)\s+people\s+(?:work|employed)',
        r'employee\s+count[:\s]+([\d,]+)',
        r'approximately\s+([\d,]+)\s+employees?',
        r'over\s+([\d,]+)\s+employees?',
        r'more\s+than\s+([\d,]+)\s+employees?',
    ]
    
    # Collect all matches and pick the most common/likely one
    all_matches = []
    for pattern in employee_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        for match in matches:
            num = match.replace(',', '')
            try:
                # Validate it's a reasonable employee count (between 100 and 10 million)
                num_int = int(num)
                if 100 <= num_int <= 10000000:
                    all_matches.append(num)
            except:
                pass
    
    if all_matches:
        # Return the most common or largest reasonable number
        from collections import Counter
        counts = Counter(all_matches)
        most_common = counts.most_common(1)[0][0]
        return most_common
    
    return None


def get_company_joke(company_name: str) -> str:
    """Return a professional, light joke related to the company"""
    jokes = [
        f"Why did {company_name} hire a mathematician? Because they needed someone to count their success! 😊",
        f"What's {company_name}'s favorite programming language? Python... because it scales! 🐍",
        f"How does {company_name} stay ahead? They're always one step ahead of the competition! 🚀",
        f"Why is {company_name} so successful? Because they know how to turn data into decisions! 📊",
        f"What's {company_name}'s secret? They innovate faster than you can say 'disruption'! 💡",
    ]
    import random
    return random.choice(jokes)


def is_irrelevant_company_question(user_message: str, company_name: str) -> bool:
    """Check if question is irrelevant to the company"""
    message_lower = user_message.lower()
    company_lower = company_name.lower()
    
    # Check for completely off-topic questions
    off_topic_keywords = [
        'weather', 'sports', 'movie', 'music', 'recipe', 'cooking', 
        'travel', 'vacation', 'personal', 'my', 'i am', 'i feel',
        'prime minister', 'president', 'politics', 'government', 'country',
        'capital', 'population', 'history', 'geography', 'science',
        'math', 'homework', 'school', 'university', 'food', 'restaurant'
    ]
    
    # If question contains off-topic keywords and no company/business keywords
    has_off_topic = any(kw in message_lower for kw in off_topic_keywords)
    business_keywords = ['revenue', 'employees', 'competitors', 'products', 'services', 
                        'company', 'business', 'overview', 'about', 'what is', 'tell me',
                        'ceo', 'founder', 'founded', 'headquarters']
    has_business = any(kw in message_lower for kw in business_keywords)
    
    if has_off_topic and not has_business:
        return True
    
    # If company name is not mentioned and question is not about business/company topics
    if company_lower not in message_lower and not has_business:
        # Check if it's asking about something completely unrelated
        if any(word in message_lower for word in ['who is', 'what is', 'tell me about']) and not has_business:
            return True
    
    return False


def get_professional_irrelevant_response(company_name: str) -> str:
    """Get professional response for irrelevant questions"""
    responses = [
        f"I'm here to help you with information about {company_name} based on my research. You can ask about our products, services, employees, revenue, competitors, SWOT, team, or an overall company overview. Please feel free to ask any question related to our offerings, company performance, or general company details, and I'll provide the information you need.",
        f"I'd love to help you learn more about {company_name}. Please ask a question about our offerings or company information.",
        f"I specialize in providing information about {company_name}'s business, products, and services. How can I help you with that?",
        f"To better assist you, could you ask a question related to {company_name}'s business operations, products, or company information?",
    ]
    import random
    return random.choice(responses)

