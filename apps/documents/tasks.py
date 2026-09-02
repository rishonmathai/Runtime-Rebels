from celery import shared_task
from django.utils import timezone
from .models import Document, OCRResult, ExtractedField, ShareLink
from .services import OCRClientService, DuplicateDetectionService
import logging

logger = logging.getLogger(__name__)

@shared_task
def process_document_ocr(document_id):
    try:
        document = Document.objects.get(id=document_id)
        document.status = 'PROCESSING'
        document.save(update_fields=['status'])

        ocr_service = OCRClientService()
        result_data = ocr_service.process_document(document.id, document.stored_file_key)

        ocr_result, created = OCRResult.objects.get_or_create(document=document)
        ocr_result.raw_text = result_data.get('raw_text', '')
        ocr_result.structured_data = result_data.get('structured_data', {})
        ocr_result.processing_time_ms = result_data.get('processing_time_ms')
        ocr_result.save()

        # Clear any prior OCR extracted fields to avoid duplicates
        ExtractedField.objects.filter(document=document, source='ocr').delete()

        # Support extracted_fields list or structured_data dict (mutually exclusive fallback)
        extracted_fields = result_data.get('extracted_fields', [])
        if isinstance(extracted_fields, list) and len(extracted_fields) > 0:
            for f_item in extracted_fields:
                ExtractedField.objects.create(
                    document=document,
                    field_name=f_item.get('field_name', ''),
                    field_value=f_item.get('field_value', ''),
                    confidence_score=f_item.get('confidence', 0.95),
                    source='ocr'
                )
        else:
            structured_data = result_data.get('structured_data', {})
            if isinstance(structured_data, dict):
                for field_name, value_data in structured_data.items():
                    field_value = value_data.get('value', '') if isinstance(value_data, dict) else str(value_data)
                    confidence = value_data.get('confidence', 0.95) if isinstance(value_data, dict) else 0.95
                    ExtractedField.objects.create(
                        document=document,
                        field_name=field_name,
                        field_value=field_value,
                        confidence_score=confidence,
                        source='ocr'
                    )

        document.status = 'REVIEW_NEEDED'
        document.save(update_fields=['status'])
        
        try:
            from apps.notifications.models import Notification
            Notification.objects.create(
                user=document.owner,
                event_type='OCR_COMPLETED',
                title=f'OCR Completed for {document.original_filename}',
                message='Document analysis is complete. Please review the extracted fields.',
                related_document=document
            )
        except Exception:
            pass

    except Document.DoesNotExist:
        logger.error(f"Document {document_id} not found.")
    except Exception as e:
        logger.error(f"Error processing OCR for document {document_id}: {e}")
        try:
            doc = Document.objects.get(id=document_id)
            doc.status = 'FAILED'
            doc.save(update_fields=['status'])
        except Document.DoesNotExist:
            pass

@shared_task
def check_document_duplicates(document_id):
    try:
        document = Document.objects.get(id=document_id)
        dup_service = DuplicateDetectionService()
        has_duplicates, duplicates = dup_service.check_duplicates(document)
        if has_duplicates:
            # Here we could flag the document or notify the user
            pass
    except Document.DoesNotExist:
        pass

@shared_task
def cleanup_expired_share_links():
    expired_links = ShareLink.objects.filter(expires_at__lt=timezone.now(), is_revoked=False)
    count = expired_links.update(is_revoked=True)
    logger.info(f"Cleaned up {count} expired share links.")
