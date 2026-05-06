#!/usr/bin/env python3
"""
Quick verification that all components are working correctly.
"""

import sys
import importlib

def test_imports():
    """Test that all required modules can be imported"""
    modules = [
        'numpy',
        'pandas',
        'streamlit',
        'plotly',
        'scipy',
        'matplotlib'
    ]
    
    print("🔍 Checking dependencies...")
    all_ok = True
    
    for module in modules:
        try:
            importlib.import_module(module)
            print(f"✓ {module}")
        except ImportError:
            print(f"✗ {module} - NOT INSTALLED")
            all_ok = False
    
    return all_ok

def test_project_structure():
    """Test that all project files exist"""
    from pathlib import Path
    
    required_files = [
        'app.py',
        'simulator.py',
        'requirements.txt',
        'src/__init__.py',
        'src/simulation/__init__.py',
        'src/simulation/data_generator.py',
        'src/simulation/environment.py',
        'src/voting_rules/__init__.py',
        'src/voting_rules/approval.py',
        'src/voting_rules/phragmen.py',
        'src/voting_rules/consensus.py',
        'src/voting_rules/quota.py',
        'src/delegates/__init__.py',
        'src/delegates/delegate.py',
        'src/visualizations/__init__.py',
        'src/visualizations/plots.py',
    ]
    
    print("\n📂 Checking project structure...")
    all_ok = True
    
    for file in required_files:
        path = Path(file)
        if path.exists():
            print(f"✓ {file}")
        else:
            print(f"✗ {file} - MISSING")
            all_ok = False
    
    return all_ok

def test_simulation():
    """Test that simulation can run"""
    print("\n🧪 Testing simulation...")
    
    try:
        from simulator import SimulationRunner, SimulationConfig
        
        # Small test simulation
        config = SimulationConfig(
            num_rounds=5,
            num_voters=10,
            num_majority=7,
            num_minority=3
        )
        
        runner = SimulationRunner(config)
        print("✓ SimulationRunner created")
        
        # Initialize
        runner.initialize_simulation()
        print("✓ Simulation initialized")
        
        # Run full turnout (quick test)
        runner.run_full_turnout()
        print("✓ Full turnout simulation completed")
        
        return True
    except Exception as e:
        print(f"✗ Simulation test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("🗳️ Voting with Artificial Delegates - Verification")
    print("=" * 50)
    print()
    
    results = []
    
    # Test imports
    results.append(("Dependencies", test_imports()))
    
    # Test structure
    results.append(("Project Structure", test_project_structure()))
    
    # Test simulation
    results.append(("Simulation", test_simulation()))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 50)
    
    all_passed = True
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {test_name}")
        if not passed:
            all_passed = False
    
    print("=" * 50)
    
    if all_passed:
        print("\n✅ All checks passed! You can now run:")
        print("   streamlit run app.py")
        print("\nOr use the run script:")
        print("   bash run.sh")
        return 0
    else:
        print("\n❌ Some checks failed. Please fix the issues above.")
        print("\nTip: Install dependencies with:")
        print("   pip install -r requirements.txt")
        return 1

if __name__ == '__main__':
    sys.exit(main())
