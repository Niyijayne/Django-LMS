from django import forms
from .models import Material, Result

# Allows authorized users to upload course materials
class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ['title', 'file']
        widgets = {
            'title': forms.TextInput(attrs={'class':'form-control'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
        }

# Allows lecturer to store student results
class ResultForm(forms.ModelForm):
    class Meta:
        model = Result
        fields = ['enrollment', 'score', 'transcript_file']