from django.shortcuts import render
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import User  # Assuming this is a custom user model; change if using Django's built-in User
from django.core.files.storage import FileSystemStorage




def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        age = request.POST.get('age')

        profile_picture = request.FILES.get('profile_picture')  # Handle file upload

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
            return redirect('register')

        user = User(name=name, email=email, password=password, age=age)

        if profile_picture:
            fs = FileSystemStorage()
            filename = fs.save(profile_picture.name, profile_picture)
            user.profile_picture = filename

        user.save()

        messages.success(request, 'Registration successful! Please login.')
        return redirect('ulogin')

    return render(request, 'register.html')



def ulogin(request):
    if request.method == 'POST':
        email = request.POST.get('email')  # Get the username or email
        password = request.POST.get('password')  # Get the password

        # Check if the user exists and the password is correct
        try:
            user = User.objects.get(email=email)
            if user.password == password:  # Be cautious about plain text password comparison
                # Log the user in (you may want to set a session or token here)
                request.session['user_id'] = user.id  # Store user ID in session
                messages.success(request, 'Login successful!')
                return redirect('udashboard')  # Redirect to the index page or desired page
            else:
                messages.error(request, 'Invalid email or password. Please try again.')
        except User.DoesNotExist:
            messages.error(request, 'Invalid email or password. Please try again.')

    return render(request, 'ulogin.html')

def udashboard(req):
    return render(req,'udashboard.html')

from django.shortcuts import render
from django.http import HttpResponse
import joblib
import pandas as pd

# Load the saved models (Random Forest, Scaler, and Encoders)
rf_model = joblib.load('rf_model.pkl')  # Assuming you've saved your trained model
scaler = joblib.load('scaler.pkl')  # Assuming you've saved the scaler used during training
protocol_encoder = joblib.load('protocol_encoder.pkl')  # Assuming saved during training
source_ip_encoder = joblib.load('source_ip_encoder.pkl')  # Assuming saved during training
destination_ip_encoder = joblib.load('destination_ip_encoder.pkl')  # Assuming saved during training

def prediction(request):
    if request.method == 'POST':
        # Get the input data from the form
        new_data = pd.DataFrame({
            'Duration': [float(request.POST['Duration'])],
            'Protocol': [request.POST['Protocol']],
            'SourceIP': [request.POST['SourceIP']],
            'DestinationIP': [request.POST['DestinationIP']],
            'SourcePort': [int(request.POST['SourcePort'])],
            'DestinationPort': [int(request.POST['DestinationPort'])],
            'PacketCount': [int(request.POST['PacketCount'])],
            'ByteCount': [int(request.POST['ByteCount'])]
        })
        
        # Preprocessing: Encoding categorical columns using LabelEncoder
        new_data['Protocol'] = protocol_encoder.transform(new_data['Protocol'])
        new_data['SourceIP'] = source_ip_encoder.transform(new_data['SourceIP'])
        new_data['DestinationIP'] = destination_ip_encoder.transform(new_data['DestinationIP'])

        # Scaling the continuous features using the same scaler as during training
        new_data[['Duration', 'SourcePort', 'DestinationPort', 'PacketCount', 'ByteCount']] = scaler.transform(
            new_data[['Duration', 'SourcePort', 'DestinationPort', 'PacketCount', 'ByteCount']]
        )

        # Predict using the trained Random Forest model
        prediction = rf_model.predict(new_data)

        # Get the prediction probabilities
        probabilities = rf_model.predict_proba(new_data)

        # Define the dynamic threshold value
        threshold = 0.6  # You can modify this value dynamically

        # Get the probability of 'attack' (second column in the probabilities array)
        attack_probability = probabilities[0][1]
        normal_probability = probabilities[0][0]

        # Classify based on the dynamic threshold
        if attack_probability > threshold:
            prediction_label = 'normal'
        else:
            prediction_label = 'attack'

        # Prepare context for rendering the result in HTML
        context = {
            'prediction_label': prediction_label,
            'attack_probability': attack_probability,
            'normal_probability': normal_probability
        }
        
        return render(request, 'prediction.html', context)
    
    return render(request, 'prediction.html')
