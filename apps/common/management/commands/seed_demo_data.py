import os
import uuid
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model

class Command(BaseCommand):
    help = 'Seeds complete realistic demo data for Pramaan backend'

    def handle(self, *args, **kwargs):
        from apps.accounts.models import User, UserSettings
        from apps.organizations.models import Organization, OrganizationMembership
        from apps.documents.models import DocumentCategory, DocumentType, Document, ExtractedField, OCRResult, DocumentComparison, ShareLink
        from apps.verification.models import VerificationAction, Application, HITLQueueItem, ValidationResult
        from apps.notifications.models import Notification, Reminder
        from apps.audit.models import AuditLog
        from apps.dashboard.models import SystemSettings

        self.stdout.write(self.style.NOTICE('Starting Pramaan demo data seeding...'))

        # 1. Create Document Categories
        categories_data = [
            {'name': 'Identity', 'description': 'Government issued personal identification documents'},
            {'name': 'Education', 'description': 'Academic degrees, diplomas, marksheets and certificates'},
            {'name': 'Financial', 'description': 'Bank statements, tax returns, salary slips, invoices'},
            {'name': 'Health', 'description': 'Medical records, health insurance, vaccination certificates'},
        ]
        categories = {}
        for cat in categories_data:
            obj, _ = DocumentCategory.objects.get_or_create(name=cat['name'], defaults={'description': cat['description']})
            categories[cat['name']] = obj
        self.stdout.write(self.style.SUCCESS(f'Created {len(categories)} document categories.'))

        # 2. Create Document Types
        types_data = [
            ('Identity', 'Passport', 'International travel & identity passport document'),
            ('Identity', 'Aadhaar Card', 'Unique 12-digit Indian national identity card'),
            ('Identity', 'PAN Card', 'Permanent Account Number card for taxation'),
            ('Identity', 'Driver License', 'Motor vehicle driver authorization license'),
            ('Identity', 'Voter ID', 'Election Commission of India voter identity card'),
            ('Financial', 'Utility Bill', 'Electricity, water or gas proof of address bill'),
            ('Financial', 'Bank Statement', 'Official banking transactional ledger statement'),
            ('Financial', 'Rental Agreement', 'Registered residential or commercial lease contract'),
            ('Health', 'Insurance Policy', 'Health or general risk insurance policy document'),
            ('Education', 'Degree Certificate', 'University recognized graduation degree certificate'),
            ('Identity', 'Other Document', 'General miscellaneous verified document'),
        ]
        doc_types = {}
        for cat_name, type_name, desc in types_data:
            cat = categories[cat_name]
            obj, _ = DocumentType.objects.get_or_create(category=cat, name=type_name, defaults={'description': desc})
            doc_types[type_name] = obj
        self.stdout.write(self.style.SUCCESS(f'Created {len(doc_types)} document types.'))

        # 3. Create Platform Admin
        admin_email = 'admin@pramaan.gov.in'
        admin_user, created = User.objects.get_or_create(
            email=admin_email,
            defaults={
                'username': 'admin',
                'first_name': 'Pramaan',
                'last_name': 'Administrator',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
                'is_email_verified': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
        self.stdout.write(self.style.SUCCESS(f'Admin user ready: {admin_email} / admin123'))

        # 4. Create Citizen Demo User (Alex Johnson)
        citizen_email = 'alex@example.com'
        citizen_user, created = User.objects.get_or_create(
            email=citizen_email,
            defaults={
                'username': 'alex_johnson',
                'first_name': 'Alex',
                'last_name': 'Johnson',
                'role': User.Role.CITIZEN,
                'use_case': User.UseCase.GENERAL,
                'phone': '+91 98765 43210',
                'date_of_birth': date(1995, 8, 15),
                'address': '123 MG Road, Andheri West, Mumbai, Maharashtra 400058',
                'is_email_verified': True,
            }
        )
        if created:
            citizen_user.set_password('citizen123')
            citizen_user.save()
        self.stdout.write(self.style.SUCCESS(f'Citizen user ready: {citizen_email} / citizen123'))

        # 5. Create Enterprise & Members
        org, _ = Organization.objects.get_or_create(
            name='Pramaan Demo Enterprise',
            defaults={
                'registration_number': 'ORG-2026-01842',
                'industry': 'Education',
                'email': 'contact@pramaanenterprise.in',
                'phone': '+91 22 4567 8900',
                'status': Organization.Status.ACTIVE,
                'required_document_types': ['Identity Proof', 'Education Certificate', 'Address Proof'],
            }
        )

        members_data = [
            ('Ananya', 'Shah', 'ananya@example.com', OrganizationMembership.MemberRole.ADMIN),
            ('Rahul', 'Mehta', 'rahul@example.com', OrganizationMembership.MemberRole.VERIFIER),
            ('Priya', 'Iyer', 'priya@example.com', OrganizationMembership.MemberRole.VIEWER),
            ('Dev', 'Patel', 'dev@example.com', OrganizationMembership.MemberRole.VERIFIER),
        ]
        for f_name, l_name, email, role in members_data:
            m_user, c = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': email.split('@')[0],
                    'first_name': f_name,
                    'last_name': l_name,
                    'role': User.Role.ENTERPRISE,
                    'phone': '+91 98200 12345',
                    'is_email_verified': True,
                }
            )
            if c:
                m_user.set_password('enterprise123')
                m_user.save()
            OrganizationMembership.objects.get_or_create(
                organization=org,
                user=m_user,
                defaults={'role': role}
            )
        self.stdout.write(self.style.SUCCESS(f'Enterprise created with {len(members_data)} members.'))

        # 6. Create Citizen Documents
        citizen_docs = [
            {
                'name': 'Passport_2024.pdf',
                'type': 'Passport',
                'status': 'VERIFIED',
                'doc_num': 'P8942103',
                'expiry': date.today() + timedelta(days=365*5),
                'issuer': 'Regional Passport Office, Mumbai',
                'fields': [
                    ('Full Name', 'Alex Johnson', 0.98, 'ocr'),
                    ('Passport Number', 'P8942103', 0.99, 'ocr'),
                    ('Nationality', 'Indian', 0.99, 'ocr'),
                    ('Date of Birth', '15/08/1995', 0.97, 'ocr'),
                    ('Expiry Date', str(date.today() + timedelta(days=365*5)), 0.96, 'ocr'),
                ]
            },
            {
                'name': 'Driver_License.pdf',
                'type': 'Driver License',
                'status': 'REVIEW_NEEDED',
                'doc_num': 'MH-02-2018-0091823',
                'expiry': date.today() + timedelta(days=365*2),
                'issuer': 'Maharashtra Transport Authority',
                'fields': [
                    ('Full Name', 'Alex Johnson', 0.94, 'ocr'),
                    ('License Number', 'MH-02-2018-0091823', 0.95, 'ocr'),
                    ('Date of Birth', '15/08/1995', 0.93, 'ocr'),
                    ('Blood Group', 'O+', 0.72, 'ocr'),
                ]
            },
            {
                'name': 'Aadhaar_Card.pdf',
                'type': 'Aadhaar Card',
                'status': 'VERIFIED',
                'doc_num': '8912 3456 7890',
                'expiry': None,
                'issuer': 'UIDAI',
                'fields': [
                    ('Full Name', 'Alex Johnson', 0.98, 'ocr'),
                    ('Aadhaar Number', '8912 3456 7890', 0.99, 'ocr'),
                    ('Date of Birth', '15/08/1995', 0.99, 'ocr'),
                    ('Gender', 'Male', 0.98, 'ocr'),
                ]
            }
        ]

        for d_info in citizen_docs:
            d_type = doc_types.get(d_info['type'])
            doc, _ = Document.objects.get_or_create(
                owner=citizen_user,
                original_filename=d_info['name'],
                defaults={
                    'category': d_type.category if d_type else None,
                    'document_type': d_type,
                    'status': d_info['status'],
                    'stored_file_key': f'documents/sample_{d_info["name"]}',
                    'mime_type': 'application/pdf',
                    'file_size': 1024 * 350,
                    'document_number': d_info['doc_num'],
                    'expiry_date': d_info['expiry'],
                    'issuing_authority': d_info['issuer'],
                }
            )
            for f_name, f_val, conf, src in d_info['fields']:
                ExtractedField.objects.get_or_create(
                    document=doc,
                    field_name=f_name,
                    defaults={
                        'field_value': f_val,
                        'confidence_score': conf,
                        'source': src,
                        'is_reviewed': True if d_info['status'] == 'VERIFIED' else False,
                    }
                )

        # 7. Create In-App Notifications & Reminders
        Notification.objects.get_or_create(
            user=citizen_user,
            title='Passport Verified Successfully',
            defaults={
                'event_type': 'VERIFIED',
                'message': 'Your Passport_2024.pdf has been verified and stamped.',
                'is_read': False,
            }
        )
        Notification.objects.get_or_create(
            user=citizen_user,
            title='Review Needed for Driver License',
            defaults={
                'event_type': 'REVIEW_NEEDED',
                'message': 'Driver_License.pdf has 1 low-confidence field needing your confirmation.',
                'is_read': False,
            }
        )

        Reminder.objects.get_or_create(
            user=citizen_user,
            title='Renew Driver License',
            defaults={
                'description': 'Driver License renewal is due in 30 days.',
                'due_date': date.today() + timedelta(days=30),
                'priority': 'HIGH',
                'is_completed': False,
            }
        )

        # 8. Create Audit Logs
        AuditLog.objects.get_or_create(
            event_name='USER_LOGIN',
            module='AUTHENTICATION',
            defaults={
                'actor': citizen_user,
                'target_resource': 'Auth Token Exchange',
                'description': 'Alex Johnson logged in successfully via web portal.',
                'status': 'SUCCESS',
                'ip_address': '127.0.0.1',
            }
        )
        AuditLog.objects.get_or_create(
            event_name='DOCUMENT_VERIFIED',
            module='DOCUMENTS',
            defaults={
                'actor': admin_user,
                'target_resource': 'Passport_2024.pdf',
                'description': 'Document authenticity and digital signature verified.',
                'status': 'SUCCESS',
                'ip_address': '127.0.0.1',
            }
        )

        # 9. System Settings
        SystemSettings.objects.get_or_create(
            key='general_config',
            defaults={
                'description': 'Pramaan Global System Settings',
                'value': {
                    'app_name': 'Pramaan',
                    'version': '1.0.0',
                    'max_upload_size_mb': 10,
                    'default_retention_days': 365,
                }
            }
        )

        self.stdout.write(self.style.SUCCESS('Successfully seeded full Pramaan demo dataset!'))
