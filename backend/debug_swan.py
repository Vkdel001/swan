#!/usr/bin/env python3

print("🚀 Debug script starting...")

# Test just the main function call
if __name__ == "__main__":
    print("🦢 In main block - about to call function...")
    
    # Import the function from the SWAN script
    try:
        import sys
        sys.path.append('.')
        from Motor_Insurance_Renewal_SWAN import create_swan_motor_renewal_pdf
        print("✅ Successfully imported function")
        
        # Call the function
        create_swan_motor_renewal_pdf()
        print("✅ Function completed")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()