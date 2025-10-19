from django.shortcuts import render,redirect
from django.contrib import messages


def index(req):
    return render(req, 'index.html')

def about(request):
    return render(request, 'about.html')

def contact(request):
    return render(request, 'contact.html')
def alogin(req):
    if req.method == 'POST':
        # Fetching 'admin_name' and 'admin_pwd' from the POST request
        name = req.POST.get('name')
        password = req.POST.get('password')
        
        print("Login attempt:")
        print("Admin Name:", name)
        print("Password:", password)

        # Check if the provided credentials match the expected values
        if name == 'admin' and password == 'admins':
            messages.success(req, 'You are logged in successfully.')
            return redirect('dashboard')  # Redirect to the admin dashboard page
        else:
            messages.error(req, 'Invalid admin credentials. Please try again.')
            return redirect('alogin')  # Redirect to the login page if credentials are wrong

    # Render the login page if the request method is GET
    return render(req, 'alogin.html')


def dashboard(req):
    return render(req,'dashboard.html')

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report
from tensorflow.keras import layers, models
from django.shortcuts import render  # Import render function for rendering templates

def lstm(request):
    # Step 1: Load your dataset (replace 'your_dataset.csv' with your actual file path)
    data = pd.read_csv('network_traffic_data.csv')

    # Step 2: Preprocess the data
    # Convert categorical columns to numerical using LabelEncoder (e.g., 'Protocol', 'SourceIP', 'DestinationIP')
    data['Protocol'] = LabelEncoder().fit_transform(data['Protocol'])
    data['SourceIP'] = LabelEncoder().fit_transform(data['SourceIP'])
    data['DestinationIP'] = LabelEncoder().fit_transform(data['DestinationIP'])

    # Extract features and labels
    X = data.drop(columns=['Label'])  # Features (excluding 'Label')
    y = data['Label']  # Target variable (cybercrime or not)

    # Normalize continuous features (e.g., 'Duration', 'SourcePort', 'DestinationPort', etc.)
    scaler = StandardScaler()
    X[['Duration', 'SourcePort', 'DestinationPort', 'PacketCount', 'ByteCount']] = scaler.fit_transform(
        X[['Duration', 'SourcePort', 'DestinationPort', 'PacketCount', 'ByteCount']])

    # Convert the labels to binary (0 for normal, 1 for cybercrime)
    y = LabelEncoder().fit_transform(y)

    # Split the dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Reshape the data to be compatible with LSTM (3D input format: [samples, time steps, features])
    X_train = X_train.values.reshape(X_train.shape[0], 1, X_train.shape[1])  # Reshaping for LSTM
    X_test = X_test.values.reshape(X_test.shape[0], 1, X_test.shape[1])    # Reshaping for LSTM

    # Step 3: Build the LSTM model
    model = models.Sequential()

    # Add LSTM layer
    model.add(layers.LSTM(64, activation='relu', input_shape=(X_train.shape[1], X_train.shape[2]), return_sequences=False))

    # Add Dense layer
    model.add(layers.Dense(64, activation='relu'))

    # Output layer (binary classification: 0 for normal, 1 for cybercrime)
    model.add(layers.Dense(1, activation='sigmoid'))

    # Compile the model
    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

    # Step 4: Train the model
    history = model.fit(X_train, y_train, epochs=10, batch_size=32, validation_split=0.2)

    # Step 5: Evaluate the model on the test set
    test_loss, test_acc = model.evaluate(X_test, y_test)

    # Step 6: Make predictions on the test set
    y_pred = (model.predict(X_test) > 0.5).astype("int32")

    # Step 7: Classification Metrics
    class_report = classification_report(y_test, y_pred, output_dict=True)

    # Extract specific metrics
    accuracy = class_report['accuracy']
    precision = class_report['1']['precision']
    recall = class_report['1']['recall']
    f1_score = class_report['1']['f1-score']

    # Step 8: Return the results
    return render(request, 'lstm.html', {
        'test_acc': test_acc * 100,
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1_score
    })
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report
from tensorflow.keras import layers, models
from django.shortcuts import render  # Import render function for rendering templates

def cnn(request):
    # Step 1: Load your dataset (replace 'network_traffic_data.csv' with your actual file path)
    data = pd.read_csv('network_traffic_data.csv')

    # Step 2: Preprocess the data
    # Convert categorical columns to numerical using LabelEncoder (e.g., 'Protocol', 'SourceIP', 'DestinationIP')
    data['Protocol'] = LabelEncoder().fit_transform(data['Protocol'])
    data['SourceIP'] = LabelEncoder().fit_transform(data['SourceIP'])
    data['DestinationIP'] = LabelEncoder().fit_transform(data['DestinationIP'])

    # Extract features and labels
    X = data.drop(columns=['Label'])  # Features (excluding 'Label')
    y = data['Label']  # Target variable (cybercrime or not)

    # Normalize continuous features (e.g., 'Duration', 'SourcePort', 'DestinationPort', etc.)
    scaler = StandardScaler()
    X[['Duration', 'SourcePort', 'DestinationPort', 'PacketCount', 'ByteCount']] = scaler.fit_transform(
        X[['Duration', 'SourcePort', 'DestinationPort', 'PacketCount', 'ByteCount']]
    )

    # Convert the labels to binary (0 for normal, 1 for cybercrime)
    y = LabelEncoder().fit_transform(y)

    # Split the dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Reshape the data to be compatible with CNN (3D input format: [samples, time steps, features])
    X_train = X_train.values.reshape(X_train.shape[0], X_train.shape[1], 1)  # Reshaping for CNN (1 channel for each feature)
    X_test = X_test.values.reshape(X_test.shape[0], X_test.shape[1], 1)  # Reshaping for CNN

    # Step 3: Build the CNN model
    model = models.Sequential()
    
    # Convolutional Layer
    model.add(layers.Conv1D(filters=64, kernel_size=2, activation='relu', padding='same', input_shape=(X_train.shape[1], 1)))
    
    # Pooling Layer
    model.add(layers.MaxPooling1D(pool_size=2, padding='same'))
    
    # Add another convolutional layer
    model.add(layers.Conv1D(filters=64, kernel_size=2, activation='relu', padding='same'))
    
    # Add another pooling layer
    model.add(layers.MaxPooling1D(pool_size=2, padding='same'))
    
    # Flatten the output from the convolutional layers
    model.add(layers.Flatten())
    
    # Fully connected Dense layer
    model.add(layers.Dense(128, activation='relu'))
    
    # Dropout to prevent overfitting
    model.add(layers.Dropout(0.5))
    
    # Output layer (binary classification: 0 for normal, 1 for cybercrime)
    model.add(layers.Dense(1, activation='sigmoid'))
    
    # Compile the model
    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    
    # Step 4: Train the model
    history = model.fit(X_train, y_train, epochs=10, batch_size=32, validation_split=0.2)
    
    # Step 5: Evaluate the model on the test set
    test_loss, test_acc = model.evaluate(X_test, y_test)
    
    # Step 6: Make predictions on the test set
    y_pred = (model.predict(X_test) > 0.5).astype("int32")
    
    # Step 7: Classification Metrics
    class_report = classification_report(y_test, y_pred, output_dict=True)
    
    # Extract specific metrics
    accuracy = class_report['accuracy']
    precision = class_report['1']['precision']
    recall = class_report['1']['recall']
    f1_score = class_report['1']['f1-score']
    
    # Step 8: Return the results
    return render(request, 'cnn.html', {
        'test_acc': test_acc * 100,
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1_score
    })
from django.shortcuts import render
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
import pandas as pd
import joblib

def svm(request):
    # Import necessary libraries
    # ------------------------------
    # Load the dataset
    data = pd.read_csv('network_traffic_data.csv')
    print("\n✅ Data loaded successfully. Shape:", data.shape)

    # ------------------------------
    # Preprocess the data
    protocol_encoder = LabelEncoder().fit(data['Protocol'])
    data['Protocol'] = protocol_encoder.transform(data['Protocol'])

    source_ip_encoder = LabelEncoder().fit(data['SourceIP'])
    data['SourceIP'] = source_ip_encoder.transform(data['SourceIP'])

    destination_ip_encoder = LabelEncoder().fit(data['DestinationIP'])
    data['DestinationIP'] = destination_ip_encoder.transform(data['DestinationIP'])

    # Extract features and labels
    X = data.drop(columns=['Label'])  # Features (all except 'Label')
    y = data['Label']  # Target variable (cybercrime or normal)

    # Normalize continuous features
    scaler = StandardScaler()
    X[['Duration', 'SourcePort', 'DestinationPort', 'PacketCount', 'ByteCount']] = scaler.fit_transform(
        X[['Duration', 'SourcePort', 'DestinationPort', 'PacketCount', 'ByteCount']]
    )

    # Encode labels
    label_encoder = LabelEncoder().fit(y)
    y = label_encoder.transform(y)

    # Split the dataset into train and test sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print("\n✅ Data split into train and test sets.")

    # ------------------------------
    # Train the SVM Model
    svm_model = SVC(kernel='rbf', C=1.0, gamma='scale', random_state=42)
    svm_model.fit(X_train, y_train)
    print("\n✅ SVM model trained successfully.")

    # Save the trained model
    joblib.dump(svm_model, 'svm_model.pkl')
    joblib.dump(scaler, 'scaler.pkl')
    joblib.dump(label_encoder, 'label_encoder.pkl')

    # ------------------------------
    # Make predictions and evaluate the model
    y_pred = svm_model.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='binary')
    recall = recall_score(y_test, y_pred, average='binary')
    f1 = f1_score(y_test, y_pred, average='binary')

    classification_rep = classification_report(y_test, y_pred)
    confusion_mat = confusion_matrix(y_test, y_pred)

    # Pass the metrics to the Django template
    return render(request, 'svm.html', {
        'accuracy': accuracy * 100,
        'precision': precision * 100,
        'recall': recall * 100,
        'f1_score': f1 * 100,
        'classification_report': classification_rep,
        'confusion_matrix': confusion_mat
    })
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score, precision_score, recall_score, f1_score
from sklearn.utils import resample
import joblib
from django.shortcuts import render  # Assuming you're using Django for rendering

def rf(req):
    # Step 1: Load your dataset
    data = pd.read_csv('network_traffic_data.csv')  # Make sure your CSV path is correct

    # Step 2: Preprocess the data
    # Convert categorical columns to numerical using LabelEncoder (e.g., 'Protocol', 'SourceIP', 'DestinationIP')
    protocol_encoder = LabelEncoder()
    source_ip_encoder = LabelEncoder()
    destination_ip_encoder = LabelEncoder()

    data['Protocol'] = protocol_encoder.fit_transform(data['Protocol'])
    data['SourceIP'] = source_ip_encoder.fit_transform(data['SourceIP'])
    data['DestinationIP'] = destination_ip_encoder.fit_transform(data['DestinationIP'])

    # Extract features (X) and labels (y)
    X = data.drop(columns=['Label'])  # Features (excluding 'Label')
    y = data['Label']  # Target variable (cybercrime or not)

    # Normalize continuous features using StandardScaler
    scaler = StandardScaler()
    X[['Duration', 'SourcePort', 'DestinationPort', 'PacketCount', 'ByteCount']] = scaler.fit_transform(
        X[['Duration', 'SourcePort', 'DestinationPort', 'PacketCount', 'ByteCount']]
    )

    # Step 3: Handling class imbalance (if necessary)
    # Use upsampling to balance the classes if 'Attack' and 'Normal' are imbalanced
    X_upsampled, y_upsampled = resample(X[y == 'Attack'], y[y == 'Attack'], 
                                        replace=True, n_samples=X[y == 'Normal'].shape[0], random_state=42)
    X = pd.concat([X[y == 'Normal'], X_upsampled])
    y = pd.concat([y[y == 'Normal'], y_upsampled])

    # Step 4: Split the dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Step 5: Train the Random Forest model
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_model.fit(X_train, y_train)

    # Step 6: Evaluate the model
    y_pred = rf_model.predict(X_test)

    # Step 7: Print evaluation metrics
    accuracy = accuracy_score(y_test, y_pred) * 100
    precision = precision_score(y_test, y_pred, average='binary', pos_label='Attack') * 100
    recall = recall_score(y_test, y_pred, average='binary', pos_label='Attack') * 100
    f1 = f1_score(y_test, y_pred, average='binary', pos_label='Attack') * 100

    # Print metrics to console
    print(f"Random Forest Accuracy: {accuracy:.2f}%")
    print(f"Precision: {precision:.2f}%")
    print(f"Recall: {recall:.2f}%")
    print(f"F1 Score: {f1:.2f}%")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))

    # Step 8: Save the model, scaler, and label encoders for later use
    joblib.dump(rf_model, 'rf_model.pkl')
    joblib.dump(scaler, 'scaler.pkl')
    joblib.dump(protocol_encoder, 'protocol_encoder.pkl')
    joblib.dump(source_ip_encoder, 'source_ip_encoder.pkl')
    joblib.dump(destination_ip_encoder, 'destination_ip_encoder.pkl')

    # Step 9: Return the metrics to the HTML template for display
    context = {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'classification_report': classification_report(y_test, y_pred)
    }

    return render(req, 'rf.html', context)

import matplotlib.pyplot as plt
import numpy as np
import io
import base64

def comparison(req):
    # Metrics for each model
    models = ['LSTM', 'CNN', 'SVM', 'Random Forest']
    metrics = ['Accuracy']
    scores = {
        'LSTM': [50],
        'CNN': [51],
        'SVM': [49],
        'Random Forest': [91]
    }

    # Bar width
    bar_width = 0.2
    index = np.arange(len(metrics))

    # Plot each metric as a bar chart for each model
    plt.figure(figsize=(8, 5))
    for i, model in enumerate(models):
        plt.bar(index + i * bar_width, scores[model], bar_width, label=model)

    # Add labels, legend, and title
    plt.xlabel('Metrics', fontsize=14)
    plt.ylabel('Scores', fontsize=14)
    plt.title('Model Comparison (Accuracy)', fontsize=16)
    plt.xticks(index + 1.5 * bar_width, metrics, fontsize=12)
    plt.ylim(0, 100)  # Set y-axis limit to 100
    plt.legend()

    # Save the plot to a BytesIO object
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    image_data = base64.b64encode(buffer.read()).decode('utf-8')
    plt.close()

    # Provide image data for template
    context = {
        'image_data': image_data
    }

    return render(req, 'comparison.html', context)

