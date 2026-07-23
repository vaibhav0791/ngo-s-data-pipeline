import os
import csv
from django.shortcuts import render, redirect
from django.http import HttpResponse
from dotenv import load_dotenv
from google import genai
from .forms import BeneficiaryForm
from .models import Beneficiary, Project

# Load your environment variables securely
load_dotenv()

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
    
    # Send the form and the history to the webpage
    context = {
        'form': form,
        'recent_beneficiaries': recent_beneficiaries
    }
    return render(request, 'monitoring/add_beneficiary.html', context)

def dashboard(request):
    total_projects = Project.objects.count()
    total_beneficiaries = Beneficiary.objects.count()
    ai_response = None

    if request.method == "POST" and "ai_query" in request.POST:
        user_question = request.POST.get("ai_query")
        
        project_names = list(Project.objects.values_list('name', flat=True))
        project_list_str = ", ".join(project_names) if project_names else "None"

        beneficiary_names = [f"{b.first_name} {b.last_name}" for b in Beneficiary.objects.all()]
        beneficiary_list_str = ", ".join(beneficiary_names) if beneficiary_names else "None"
        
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
            # 1. Initialize the new SDK Client using your .env key
            client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
            
            # 2. Generate content using the new syntax
            response = client.models.generate_content(
                model='gemma-4-26b-a4b-it', 
                contents=prompt
            )
            
            # Clean up the output formatting
            ai_response = response.text.replace('*', '').strip()
            
        except Exception as e:
            ai_response = f"API Error: {e}"

    context = {
        'total_projects': total_projects,
        'total_beneficiaries': total_beneficiaries,
        'ai_response': ai_response,
    }
    return render(request, 'monitoring/dashboard.html', context)

def export_beneficiaries_csv(request):
    # Create the HttpResponse object with the appropriate CSV headers
    response = HttpResponse(
        content_type='text/csv',
        headers={'Content-Disposition': 'attachment; filename="beneficiary_report.csv"'},
    )
    
    writer = csv.writer(response)
    writer.writerow(['First Name', 'Last Name', 'Project', 'Enrollment Date'])

    # Fetch and write data rows
    beneficiaries = Beneficiary.objects.all().select_related('project')
    for person in beneficiaries:
        writer.writerow([
            person.first_name, 
            person.last_name, 
            person.project.name, 
            person.enrollment_date
        ])

    return response