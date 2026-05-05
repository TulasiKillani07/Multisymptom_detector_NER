"""
Install all required dependencies for the pipeline
"""

import subprocess
import sys

print("=" * 80)
print("INSTALLING DEPENDENCIES")
print("=" * 80)

dependencies = [
    ("pip install negspacy", "negspacy (negation detection)"),
    ("pip install scispacy", "scispacy (medical NLP support)"),
]

for command, description in dependencies:
    print(f"\n📦 Installing {description}...")
    try:
        subprocess.check_call(command.split())
        print(f"   ✅ {description} installed")
    except Exception as e:
        print(f"   ⚠️  Error installing {description}: {e}")

print("\n" + "=" * 80)
print("✅ INSTALLATION COMPLETE")
print("=" * 80)
print("\nNext steps:")
print("1. Train model: python train_model.py")
print("2. Test pipeline: python test_pipeline.py")
print("3. Run API: python api.py")
