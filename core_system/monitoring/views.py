from django.shortcuts import render, redirect
from .forms import BeneficiaryForm
from dotenv import load_dotenv
from .models import Beneficiary, Project
import csv
import time
from django.http import HttpResponse
import google.generativeai as genai
load_dotenv()
import os

# Configure the AI with your secret key
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def export_beneficiaries_csv(request):
    # 1. Create the HttpResponse object with the appropriate CSV headers.
    response = HttpResponse(
        content_type='text/csv',
        headers={'Content-Disposition': 'attachment; filename="beneficiary_report.csv"'},
    )

    # 2. Create the CSV writer
    writer = csv.writer(response)

    # 3. Write the top header row for the spreadsheet
    writer.writerow(['First Name', 'Last Name', 'Project', 'Enrollment Date'])

    # 4. Fetch all beneficiaries from the database
    beneficiaries = Beneficiary.objects.all().select_related('project')

    # 5. Write data rows for each beneficiary
    for person in beneficiaries:
        writer.writerow([
            person.first_name, 
            person.last_name, 
            person.project.name, 
            person.enrollment_date
        ])

    return response
def add_beneficiary(request):
    # If the form was submitted
    if request.method == 'POST':
        form = BeneficiaryForm(request.POST)
        if form.is_valid():
            form.save() # Saves the new beneficiary directly to the database
            return redirect('add_beneficiary') # Refreshes the page for the next entry
    
    # If the user is just visiting the page for the first time
    else:
        form = BeneficiaryForm()
        
    # Fetch all existing beneficiaries to show a history log below the form
    recent_beneficiaries = Beneficiary.objects.all().order_by('-id')[:5]
def dashboard(request):
    total_projects = Project.objects.count()
    total_beneficiaries = Beneficiary.objects.count()
    ai_response = None

    if request.method == "POST" and "ai_query" in request.POST:
        user_question = request.POST.get("ai_query")
        
        # Fetch the actual names from the database
        project_names = list(Project.objects.values_list('name', flat=True))
        project_list_str = ", ".join(project_names) if project_names else "None"

        beneficiary_names = [f"{b.first_name} {b.last_name}" for b in Beneficiary.objects.all()]
        beneficiary_list_str = ", ".join(beneficiary_names) if beneficiary_names else "None"
        
        # We upgraded the prompt to strictly forbid printing the "chain of thought"
        prompt = f"""
        You are a highly professional Monitoring and Evaluation AI Assistant for an NGO.
        Here is the current real-time data from the NGO's database:
        - Total Active Projects: {total_projects} (Names: {project_list_str})
        - Total Beneficiaries: {total_beneficiaries} (Names: {beneficiary_list_str})

        The user is asking: "{user_question}"
        
        CRITICAL INSTRUCTIONS: 
        1. Answer concisely and directly using ONLY the data provided.
        2. DO NOT output your reasoning, thought process, role, options, or data context. 
        3. Output ONLY the final conversational answer.
        """

        try:
            # Connect directly to the specific model that works for your API key
            model = genai.GenerativeModel('gemma-4-26b-a4b-it')
            response = model.generate_content(prompt)
            
            # Clean up any potential markdown formatting the AI might try to add
            ai_response = response.text.replace('*', '').strip()
            
        except Exception as e:
            ai_response = f"API Error: {e}"

    context = {
        'total_projects': total_projects,
        'total_beneficiaries': total_beneficiaries,
        'ai_response': ai_response,
    }
    return render(request, 'monitoring/dashboard.html', context)

# --- KEEP YOUR CSV EXPORT FUNCTION HERE ---
def export_beneficiaries_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="beneficiaries.csv"'

    writer = csv.writer(response)
    writer.writerow(['First Name', 'Last Name', 'Enrollment Date', 'Project'])

    beneficiaries = Beneficiary.objects.all().values_list('first_name', 'last_name', 'enrollment_date', 'project__name')
    for beneficiary in beneficiaries:
        writer.writerow(beneficiary)

    return response