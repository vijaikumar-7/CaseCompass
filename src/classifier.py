import re

def classify_document(filename: str, text: str) -> str:
    """
    Classify the document type based on filename heuristics and text keywords.
    """
    text_lower = text.lower()
    filename_lower = filename.lower()
    
    # Priority: Filename keywords often win out for synthetic demos
    if 'hardship' in filename_lower or 'letter' in filename_lower:
        return 'Hardship Letter'
    if 'pay' in filename_lower or 'stub' in filename_lower or 'income' in filename_lower:
        return 'Pay Stub / Income Proof'
    if 'bank' in filename_lower or 'statement' in filename_lower and 'mortgage' not in filename_lower:
        return 'Bank Statement'
    if 'mortgage' in filename_lower or 'monthly statement' in filename_lower:
        return 'Mortgage Statement'
    if 'id' in filename_lower or 'license' in filename_lower or 'passport' in filename_lower:
        return 'Government ID'
    if 'tax' in filename_lower or '1040' in filename_lower:
        return 'Tax Return'
    if 'utility' in filename_lower or 'bill' in filename_lower:
        return 'Utility Bill / Address Proof'
        
    # Fallback to pure text heuristics:
    if 'hardship' in text_lower and 'letter' in text_lower:
        return 'Hardship Letter'
    if 'gross pay' in text_lower or 'net pay' in text_lower or 'earnings' in text_lower:
        return 'Pay Stub / Income Proof'
    if 'account balance' in text_lower or 'checking' in text_lower or 'routing number' in text_lower:
        return 'Bank Statement'
    if 'mortgage' in text_lower and 'statement' in text_lower:
        return 'Mortgage Statement'
    if 'driver' in text_lower and 'license' in text_lower:
        return 'Government ID'
        
    return 'Unknown'
