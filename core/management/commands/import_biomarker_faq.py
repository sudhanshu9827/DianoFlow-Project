# import pandas as pd
# from django.core.management.base import BaseCommand
# from core.models import TestCatalog , TestCatalogFaq
# from django.conf import settings
# import os


# class Command(BaseCommand):
#     help = 'Import biomarker FAQs from Excel and store them as TestCatalogFaqs'

#     def handle(self , *args , **kwargs):
#         file_path = os.path.join(settings.BASE_DIR, 'static', 'excel', 'Biomarkers_FAQ.xlsx')
#         if not os.path.exists(file_path):
#             print("File path not exist")
#             return
        
#         try:
#             df = pd.read_excel(file_path)
#             questions = list(df.columns)[1:]
            
#             for _, row in df.iterrows():
#                 biomarker_name = row['Biomarker']

#                 try:
#                     catalog = TestCatalog.objects.filter(name__iexact=biomarker_name.strip()).first()
#                 except TestCatalog.DoesNotExist:
#                         self.stdout.write(self.style.WARNING(f'Biomarker "{biomarker_name}" not found in TestCatalog. Skipping...'))
#                         continue
                
#                 for question in questions:
#                     answer = row[question]
#                     if pd.notna(answer):
#                         TestCatalogFaq.objects.create(
#                             test_catalog=catalog,
#                             question=question.strip(),
#                             answer=str(answer).strip()
#                         )
#                 self.stdout.write(self.style.SUCCESS(f'FAQs added for biomarker: {biomarker_name}'))

#             self.stdout.write(self.style.SUCCESS('Import completed.'))
        
#         except Exception as e:
#             self.stderr.write(f'Error: {str(e)}')
                