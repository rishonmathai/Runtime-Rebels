import re
from typing import List
from schemas.ocr_schemas import ExtractedFieldSchema

class FieldExtractor:
    PATTERNS = {
        'aadhaar_number': r'\b[2-9]{1}[0-9]{3}\s[0-9]{4}\s[0-9]{4}\b|\b[2-9]{1}[0-9]{11}\b',
        'pan_number': r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b',
        'passport_number': r'\b[A-Z]{1}[0-9]{7,8}\b',
        'dl_number': r'\b[A-Z]{2}[0-9]{2}[-\s]?[0-9]{11}\b|\b[A-Z]{2}[0-9]{13,15}\b',
        'voter_id': r'\b[A-Z]{3}[0-9]{7}\b',
        'dob': r'(?:DOB|Date of Birth|Birth Date|D\.O\.B\.?)[\s:]*([0-3]?[0-9][/-][0-1]?[0-9][/-][12][90][0-9]{2})',
        'expiry_date': r'(?:Expiry|Valid Till|Valid Upto|EXP|Expires)[\s:]*([0-3]?[0-9][/-][0-1]?[0-9][/-][12][90][0-9]{2})',
        'issue_date': r'(?:Issue Date|Date of Issue|Issued)[\s:]*([0-3]?[0-9][/-][0-1]?[0-9][/-][12][90][0-9]{2})',
        'gender': r'\b(MALE|FEMALE|TRANSGENDER|M|F)\b',
        'pincode': r'\b[1-9][0-9]{5}\b',
    }

    def extract_fields(self, raw_text: str, doc_type: str = '') -> List[ExtractedFieldSchema]:
        fields: List[ExtractedFieldSchema] = []
        if not raw_text:
            return fields

        text_upper = raw_text.upper()
        lines = [line.strip() for line in raw_text.split('\n') if line.strip()]

        # 1. Extract Aadhaar
        aadhaar_match = re.search(self.PATTERNS['aadhaar_number'], raw_text)
        if aadhaar_match:
            fields.append(ExtractedFieldSchema(
                field_name='Aadhaar Number',
                field_value=aadhaar_match.group(0).strip(),
                confidence=0.96
            ))

        # 2. Extract PAN
        pan_match = re.search(self.PATTERNS['pan_number'], text_upper)
        if pan_match:
            fields.append(ExtractedFieldSchema(
                field_name='PAN Number',
                field_value=pan_match.group(0),
                confidence=0.98
            ))

        # 3. Extract Passport
        if 'PASSPORT' in text_upper or 'REPUBLIC OF INDIA' in text_upper or doc_type.lower() == 'passport':
            passport_match = re.search(self.PATTERNS['passport_number'], text_upper)
            if passport_match:
                fields.append(ExtractedFieldSchema(
                    field_name='Passport Number',
                    field_value=passport_match.group(0),
                    confidence=0.95
                ))

        # 4. Extract Driving License
        dl_match = re.search(self.PATTERNS['dl_number'], text_upper)
        if dl_match and ('DRIVING' in text_upper or 'LICENSE' in text_upper):
            fields.append(ExtractedFieldSchema(
                field_name='Driving License Number',
                field_value=dl_match.group(0),
                confidence=0.94
            ))

        # 5. Extract Date of Birth
        dob_match = re.search(self.PATTERNS['dob'], raw_text, re.IGNORECASE)
        if dob_match:
            fields.append(ExtractedFieldSchema(
                field_name='Date of Birth',
                field_value=dob_match.group(1).strip(),
                confidence=0.95
            ))
        else:
            generic_date = re.search(r'\b([0-3]?[0-9][/-][0-1]?[0-9][/-][12][90][0-9]{2})\b', raw_text)
            if generic_date:
                fields.append(ExtractedFieldSchema(
                    field_name='Date of Birth',
                    field_value=generic_date.group(1).strip(),
                    confidence=0.78
                ))

        # 6. Extract Expiry Date
        exp_match = re.search(self.PATTERNS['expiry_date'], raw_text, re.IGNORECASE)
        if exp_match:
            fields.append(ExtractedFieldSchema(
                field_name='Expiry Date',
                field_value=exp_match.group(1).strip(),
                confidence=0.93
            ))

        # 7. Extract Issue Date
        issue_match = re.search(self.PATTERNS['issue_date'], raw_text, re.IGNORECASE)
        if issue_match:
            fields.append(ExtractedFieldSchema(
                field_name='Issue Date',
                field_value=issue_match.group(1).strip(),
                confidence=0.91
            ))

        # 8. Extract Full Name
        name_extracted = False
        for line in lines:
            name_label = re.search(r'(?:Name|Full Name|Holder Name)[\s:]+([A-Za-z\s\.\'\-]+)', line, re.IGNORECASE)
            if name_label:
                val = name_label.group(1).strip()
                if len(val) > 2:
                    fields.append(ExtractedFieldSchema(
                        field_name='Full Name',
                        field_value=val,
                        confidence=0.95
                    ))
                    name_extracted = True
                    break

        if not name_extracted and len(lines) > 0:
            for line in lines[:5]:
                clean_line = re.sub(r'[^A-Za-z\s]', '', line).strip()
                words = clean_line.split()
                if 2 <= len(words) <= 4 and all(len(w) >= 2 for w in words):
                    if not any(kw in clean_line.upper() for kw in ['GOVERNMENT', 'INDIA', 'INCOME', 'TAX', 'DEPARTMENT', 'PASSPORT', 'DRIVING', 'LICENSE', 'CARD']):
                        fields.append(ExtractedFieldSchema(
                            field_name='Full Name',
                            field_value=clean_line,
                            confidence=0.82
                        ))
                        break

        # 9. Extract Nationality
        if 'INDIAN' in text_upper or 'INDIA' in text_upper:
            fields.append(ExtractedFieldSchema(
                field_name='Nationality',
                field_value='Indian',
                confidence=0.96
            ))

        return fields
