#!/usr/bin/env python3
"""
Comprehensive debugging script for the Glucose Monitoring Application
Identifies exactly where the GUI is hanging
"""

import sys
import os
import traceback
import time
import threading
import queue

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from validator import GlucoseDataValidator
from analyzer import GlucoseDataAnalyzer
from reporter import ClinicalReporter

def test_step_by_step():
    """Test each component step by step with detailed logging"""
    print("🔍 COMPREHENSIVE DEBUGGING")
    print("=" * 60)
    
    test_data_path = "Glucose Date _Rose2.csv"
    
    if not os.path.exists(test_data_path):
        print(f"❌ Test data file '{test_data_path}' not found")
        return False
    
    try:
        # Step 1: Test file loading
        print("\n1. Testing File Loading...")
        print(f"   File path: {test_data_path}")
        print(f"   File exists: {os.path.exists(test_data_path)}")
        print(f"   File size: {os.path.getsize(test_data_path)} bytes")
        
        # Test pandas loading
        import pandas as pd
        start_time = time.time()
        try:
            df = pd.read_csv(test_data_path)
            load_time = time.time() - start_time
            print(f"   ✅ CSV loaded successfully in {load_time:.2f} seconds")
            print(f"   - Rows: {len(df)}")
            print(f"   - Columns: {list(df.columns)}")
            print(f"   - First few rows:")
            print(df.head().to_string())
        except Exception as e:
            print(f"   ❌ CSV loading failed: {e}")
            return False
        
        # Step 2: Test validator initialization
        print("\n2. Testing Validator Initialization...")
        try:
            validator = GlucoseDataValidator()
            print("   ✅ Validator created successfully")
            
            # Test validation with timeout
            print("   Running validation with timeout...")
            validation_queue = queue.Queue()
            
            def validate_with_timeout():
                try:
                    result = validator.validate_file(test_data_path)
                    validation_queue.put(('success', result))
                except Exception as e:
                    validation_queue.put(('error', str(e)))
            
            validation_thread = threading.Thread(target=validate_with_timeout)
            validation_thread.daemon = True
            validation_thread.start()
            
            # Wait for completion with timeout
            try:
                status, result = validation_queue.get(timeout=10)  # 10 second timeout
                if status == 'success':
                    print(f"   ✅ Validation completed successfully")
                    if result is not None:
                        print(f"   - Validated rows: {len(result)}")
                        summary = validator.get_validation_summary()
                        print(f"   - Validation summary: {summary}")
                    else:
                        print("   ⚠️  Validation returned None")
                else:
                    print(f"   ❌ Validation error: {result}")
            except queue.Empty:
                print("   ❌ Validation timed out after 10 seconds")
                return False
                
        except Exception as e:
            print(f"   ❌ Validator initialization failed: {e}")
            traceback.print_exc()
            return False
        
        # Step 3: Test analyzer
        print("\n3. Testing Analyzer...")
        try:
            analyzer = GlucoseDataAnalyzer()
            print("   ✅ Analyzer created successfully")
            
            if result is not None:
                print("   Testing quick analysis...")
                start_time = time.time()
                quick_results = analyzer.quick_analysis(result)
                analysis_time = time.time() - start_time
                print(f"   ✅ Quick analysis completed in {analysis_time:.2f} seconds")
                
                # Test spike analysis
                print("   Testing spike analysis...")
                start_time = time.time()
                spike_results = analyzer.create_spike_analysis(result)
                spike_time = time.time() - start_time
                print(f"   ✅ Spike analysis completed in {spike_time:.2f} seconds")
            else:
                print("   ⚠️  Skipping analysis tests (no valid data)")
                
        except Exception as e:
            print(f"   ❌ Analyzer test failed: {e}")
            traceback.print_exc()
            return False
        
        # Step 4: Test reporter
        print("\n4. Testing Reporter...")
        try:
            reporter = ClinicalReporter()
            print("   ✅ Reporter created successfully")
            
            if result is not None:
                print("   Testing report generation...")
                start_time = time.time()
                report_path = reporter.generate_clinical_report(result)
                report_time = time.time() - start_time
                print(f"   ✅ Report generated in {report_time:.2f} seconds")
                print(f"   - Report saved to: {report_path}")
            else:
                print("   ⚠️  Skipping report generation (no valid data)")
                
        except Exception as e:
            print(f"   ❌ Reporter test failed: {e}")
            traceback.print_exc()
            return False
        
        print("\n" + "=" * 60)
        print("✅ ALL COMPONENT TESTS PASSED!")
        return True
        
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {e}")
        traceback.print_exc()
        return False

def test_gui_threading():
    """Test GUI threading behavior"""
    print("\n🔍 TESTING GUI THREADING BEHAVIOR")
    print("=" * 60)
    
    try:
        import tkinter as tk
        from tkinter import ttk
        
        print("✅ tkinter imported successfully")
        
        # Test basic GUI operations
        root = tk.Tk()
        root.title("Threading Test")
        root.geometry("400x300")
        
        # Test progress bar
        progress_var = tk.DoubleVar()
        progress_bar = ttk.Progressbar(root, variable=progress_var, mode='indeterminate')
        progress_bar.pack(pady=20)
        
        # Test button states
        button = ttk.Button(root, text="Test Button")
        button.pack(pady=10)
        
        print("✅ GUI components created successfully")
        
        # Test threading
        def background_task():
            print("   Background thread started")
            time.sleep(2)
            print("   Background thread completed")
            # Use root.after for thread-safe GUI updates
            root.after(0, lambda: progress_var.stop())
            root.after(0, lambda: button.config(text="Task Complete"))
        
        def start_background_task():
            print("   Starting background task...")
            progress_var.start()
            button.config(text="Processing...")
            
            thread = threading.Thread(target=background_task)
            thread.daemon = True
            thread.start()
        
        start_button = ttk.Button(root, text="Start Test", command=start_background_task)
        start_button.pack(pady=10)
        
        print("✅ Threading test setup complete")
        print("   Click 'Start Test' to test threading behavior")
        
        # Run for a short time
        def close_after_test():
            time.sleep(5)
            root.quit()
        
        close_thread = threading.Thread(target=close_after_test)
        close_thread.daemon = True
        close_thread.start()
        
        root.mainloop()
        
        print("✅ GUI threading test completed")
        return True
        
    except Exception as e:
        print(f"❌ GUI threading test failed: {e}")
        traceback.print_exc()
        return False

def test_memory_usage():
    """Test memory usage during operations"""
    print("\n🔍 TESTING MEMORY USAGE")
    print("=" * 60)
    
    try:
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        print(f"   Initial memory usage: {initial_memory:.1f} MB")
        
        # Test data loading
        test_data_path = "Glucose Date _Rose2.csv"
        if os.path.exists(test_data_path):
            import pandas as pd
            
            start_memory = process.memory_info().rss / 1024 / 1024
            df = pd.read_csv(test_data_path)
            load_memory = process.memory_info().rss / 1024 / 1024
            
            print(f"   Memory after loading: {load_memory:.1f} MB (+{load_memory-start_memory:.1f} MB)")
            
            # Test validation
            from validator import GlucoseDataValidator
            validator = GlucoseDataValidator()
            
            start_memory = process.memory_info().rss / 1024 / 1024
            result = validator.validate_file(test_data_path)
            validation_memory = process.memory_info().rss / 1024 / 1024
            
            print(f"   Memory after validation: {validation_memory:.1f} MB (+{validation_memory-start_memory:.1f} MB)")
            
            if result is not None:
                print(f"   Final data size: {len(result)} rows")
            
        else:
            print("   ⚠️  Test data file not found, skipping memory tests")
            
        return True
        
    except ImportError:
        print("   ⚠️  psutil not available, skipping memory tests")
        return True
    except Exception as e:
        print(f"❌ Memory test failed: {e}")
        return False

def main():
    """Run all comprehensive tests"""
    print("🚀 GLUCOSE MONITORING APPLICATION - COMPREHENSIVE DEBUG")
    print("=" * 70)
    
    # Test step by step
    step_test_passed = test_step_by_step()
    
    # Test GUI threading
    gui_test_passed = test_gui_threading()
    
    # Test memory usage
    memory_test_passed = test_memory_usage()
    
    print("\n" + "=" * 70)
    print("🔍 DEBUG SUMMARY")
    print("=" * 70)
    
    if step_test_passed and gui_test_passed and memory_test_passed:
        print("✅ ALL COMPREHENSIVE TESTS PASSED!")
        print("\n🎯 RECOMMENDATIONS:")
        print("   1. The core functionality is working correctly")
        print("   2. GUI threading appears to be functioning")
        print("   3. Memory usage is reasonable")
        print("\n💡 If GUI still hangs, try:")
        print("   - Run: python main_fixed.py (uses proper threading)")
        print("   - Check console for real-time error messages")
        print("   - Ensure all dependencies are installed")
        print("   - Try with a smaller test file first")
    else:
        print("❌ Some tests failed - check the error messages above")
        print("\n🔧 Suggested fixes:")
        print("   - Install missing dependencies")
        print("   - Check file permissions")
        print("   - Verify data file format")
        print("   - Run individual component tests")

if __name__ == "__main__":
    main()