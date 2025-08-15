import unittest
from unittest.mock import patch, Mock
import sys
from io import StringIO
from service1 import student_personal_data, StudentPersonal
from service2 import student_academic_data, StudentAcademic, verify_student_exists

# Import the actual functions from the service modules
from service1 import (
    create_student,
    read_student,
    update_student,
    delete_student,
    list_students
)

from service2 import (
    create_academic_record,
    read_academic_record,
    update_academic_record,
    delete_academic_record,
    list_academic_records,
    get_complete_student_info
)

class TestStudentServices(unittest.TestCase):
    def setUp(self):
        # Clear data stores before each test
        student_personal_data.clear()
        student_academic_data.clear()
        
    # Service 1 tests
    def test_service1_create_student(self):
        student_data = StudentPersonal(
            student_id="12345",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            phone="123-456-7890",
            address="123 Main St"
        )
        
        # Test creating a student
        response = create_student(student_data)
        self.assertEqual(response.student_id, "12345")
        self.assertTrue("12345" in student_personal_data)
        
    def test_service1_create_duplicate_student(self):
        student_data = StudentPersonal(
            student_id="12345",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com"
        )
        
        # Add student to data store
        student_personal_data["12345"] = student_data
        
        # Try to create the same student again - should raise HTTPException
        with self.assertRaises(Exception):
            create_student(student_data)
        
    def test_service1_get_student(self):
        # Add student to data store
        student_data = StudentPersonal(
            student_id="12345",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com"
        )
        student_personal_data["12345"] = student_data
        
        # Get the student
        response = read_student("12345")
        self.assertEqual(response.student_id, "12345")
        self.assertEqual(response.first_name, "John")
        
    def test_service1_get_nonexistent_student(self):
        # Try to get a student that doesn't exist - should raise HTTPException
        with self.assertRaises(Exception):
            read_student("99999")
        
    def test_service1_update_student(self):
        # Add student to data store
        student_data = StudentPersonal(
            student_id="12345",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com"
        )
        student_personal_data["12345"] = student_data
        
        # Update the student
        updated_data = StudentPersonal(
            student_id="12345",
            first_name="Jane",
            last_name="Smith",
            email="jane.smith@example.com"
        )
        
        response = update_student("12345", updated_data)
        self.assertEqual(response.first_name, "Jane")
        self.assertEqual(response.email, "jane.smith@example.com")
        self.assertEqual(student_personal_data["12345"].first_name, "Jane")
        
    def test_service1_update_nonexistent_student(self):
        updated_data = StudentPersonal(
            student_id="99999",
            first_name="Jane",
            last_name="Smith",
            email="jane.smith@example.com"
        )
        
        # Try to update a student that doesn't exist - should raise HTTPException
        with self.assertRaises(Exception):
            update_student("99999", updated_data)
        
    def test_service1_delete_student(self):
        # Add student to data store
        student_data = StudentPersonal(
            student_id="12345",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com"
        )
        student_personal_data["12345"] = student_data
        
        # Delete the student
        delete_student("12345")
        self.assertFalse("12345" in student_personal_data)
        
    def test_service1_delete_nonexistent_student(self):
        # Try to delete a student that doesn't exist - should raise HTTPException
        with self.assertRaises(Exception):
            delete_student("99999")
        
    def test_service1_list_students(self):
        # Add students to data store
        student1 = StudentPersonal(
            student_id="12345",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com"
        )
        student2 = StudentPersonal(
            student_id="67890",
            first_name="Jane",
            last_name="Smith",
            email="jane.smith@example.com"
        )
        student_personal_data["12345"] = student1
        student_personal_data["67890"] = student2
        
        # List all students
        response = list_students()
        self.assertEqual(len(response), 2)
        self.assertTrue("12345" in response)
        self.assertTrue("67890" in response)
        
    # Service 2 tests
    @patch('service2.requests.get')
    def test_service2_create_academic_record_with_valid_student(self, mock_get):
        # Mock the response from service1
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        # Add student to service1 data store (needed for verification)
        student_data = StudentPersonal(
            student_id="12345",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com"
        )
        student_personal_data["12345"] = student_data
        
        academic_data = StudentAcademic(
            student_id="12345",
            courses=["Math", "Science"],
            grades={"Math": 95.0, "Science": 88.5},
            enrollment_status="active"
        )
        
        # Test creating an academic record
        response = create_academic_record("12345", academic_data)
        self.assertEqual(response.student_id, "12345")
        self.assertIn("Math", response.courses)
        self.assertTrue("12345" in student_academic_data)
        
    @patch('service2.requests.get')
    def test_service2_create_academic_record_with_invalid_student(self, mock_get):
        # Mock the response from service1 (student not found)
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        academic_data = StudentAcademic(
            student_id="99999",
            courses=["Math", "Science"],
            grades={"Math": 95.0, "Science": 88.5},
            enrollment_status="active"
        )
        
        # Try to create academic record for non-existent student - should raise HTTPException
        with self.assertRaises(Exception):
            create_academic_record("99999", academic_data)
        
    @patch('service2.requests.get')
    def test_service2_create_duplicate_academic_record(self, mock_get):
        # Mock the response from service1
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        # Add student to service1 data store
        student_data = StudentPersonal(
            student_id="12345",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com"
        )
        student_personal_data["12345"] = student_data
        
        # Add academic record to data store
        academic_data = StudentAcademic(
            student_id="12345",
            courses=["Math", "Science"],
            grades={"Math": 95.0, "Science": 88.5},
            enrollment_status="active"
        )
        student_academic_data["12345"] = academic_data
        
        # Try to create the same academic record again - should raise HTTPException
        with self.assertRaises(Exception):
            create_academic_record("12345", academic_data)
        
    @patch('service2.requests.get')
    def test_service2_get_academic_record(self, mock_get):
        # Mock the response from service1
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        # Add student to service1 data store
        student_data = StudentPersonal(
            student_id="12345",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com"
        )
        student_personal_data["12345"] = student_data
        
        # Add academic record to data store
        academic_data = StudentAcademic(
            student_id="12345",
            courses=["Math", "Science"],
            grades={"Math": 95.0, "Science": 88.5},
            enrollment_status="active"
        )
        student_academic_data["12345"] = academic_data
        
        # Get the academic record
        response = read_academic_record("12345")
        self.assertEqual(response.student_id, "12345")
        self.assertEqual(response.enrollment_status, "active")
        
    def test_service2_get_nonexistent_academic_record(self):
        # Try to get an academic record that doesn't exist - should raise HTTPException
        with self.assertRaises(Exception):
            read_academic_record("99999")
        
    @patch('service2.requests.get')
    def test_service2_update_academic_record_with_valid_student(self, mock_get):
        # Mock the response from service1
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        # Add student to service1 data store
        student_data = StudentPersonal(
            student_id="12345",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com"
        )
        student_personal_data["12345"] = student_data
        
        # Add academic record to data store
        academic_data = StudentAcademic(
            student_id="12345",
            courses=["Math", "Science"],
            grades={"Math": 95.0, "Science": 88.5},
            enrollment_status="active"
        )
        student_academic_data["12345"] = academic_data
        
        # Update the academic record
        updated_data = StudentAcademic(
            student_id="12345",
            courses=["Math", "Science", "History"],
            grades={"Math": 95.0, "Science": 88.5, "History": 92.0},
            enrollment_status="active"
        )
        
        response = update_academic_record("12345", updated_data)
        self.assertIn("History", response.courses)
        self.assertEqual(len(response.grades), 3)
        self.assertEqual(student_academic_data["12345"].courses, updated_data.courses)
        
    def test_service2_delete_academic_record(self):
        # Add academic record to data store
        academic_data = StudentAcademic(
            student_id="12345",
            courses=["Math", "Science"],
            grades={"Math": 95.0, "Science": 88.5},
            enrollment_status="active"
        )
        student_academic_data["12345"] = academic_data
        
        # Delete the academic record
        delete_academic_record("12345")
        self.assertFalse("12345" in student_academic_data)
        
    def test_service2_delete_nonexistent_academic_record(self):
        # Try to delete an academic record that doesn't exist - should raise HTTPException
        with self.assertRaises(Exception):
            delete_academic_record("99999")
        
    @patch('service2.requests.get')
    def test_service2_list_academic_records(self, mock_get):
        # Mock the response from service1
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        # Add student to service1 data store
        student_data1 = StudentPersonal(
            student_id="12345",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com"
        )
        student_data2 = StudentPersonal(
            student_id="67890",
            first_name="Jane",
            last_name="Smith",
            email="jane.smith@example.com"
        )
        student_personal_data["12345"] = student_data1
        student_personal_data["67890"] = student_data2
        
        # Add academic records to data store
        academic_data1 = StudentAcademic(
            student_id="12345",
            courses=["Math", "Science"],
            grades={"Math": 95.0, "Science": 88.5},
            enrollment_status="active"
        )
        academic_data2 = StudentAcademic(
            student_id="67890",
            courses=["History", "Literature"],
            grades={"History": 90.0, "Literature": 93.5},
            enrollment_status="active"
        )
        student_academic_data["12345"] = academic_data1
        student_academic_data["67890"] = academic_data2
        
        # List all academic records
        response = list_academic_records()
        self.assertEqual(len(response), 2)
        self.assertTrue("12345" in response)
        self.assertTrue("67890" in response)
        
    @patch('service2.requests.get')
    def test_service2_get_complete_student_info_with_academic_record(self, mock_get):
        # Mock the response from service1
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "student_id": "12345",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "phone": "123-456-7890",
            "address": "123 Main St"
        }
        mock_get.return_value = mock_response
        
        # Add academic record to data store
        academic_data = StudentAcademic(
            student_id="12345",
            courses=["Math", "Science"],
            grades={"Math": 95.0, "Science": 88.5},
            enrollment_status="active"
        )
        student_academic_data["12345"] = academic_data
        
        # Get complete student info
        response = get_complete_student_info("12345")
        self.assertEqual(response.personal_info.student_id, "12345")
        self.assertEqual(response.personal_info.first_name, "John")
        self.assertIsNotNone(response.academic_info)
        self.assertIn("Math", response.academic_info.courses)
        
    @patch('service2.requests.get')
    def test_service2_get_complete_student_info_without_academic_record(self, mock_get):
        # Mock the response from service1
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "student_id": "12345",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "phone": "123-456-7890",
            "address": "123 Main St"
        }
        mock_get.return_value = mock_response
        
        # Get complete student info (no academic record)
        response = get_complete_student_info("12345")
        self.assertEqual(response.personal_info.student_id, "12345")
        self.assertEqual(response.personal_info.first_name, "John")
        self.assertIsNone(response.academic_info)
        
    @patch('service2.requests.get')
    def test_service2_get_complete_student_info_invalid_student(self, mock_get):
        # Mock the response from service1 (student not found)
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        # Try to get complete info for non-existent student - should raise HTTPException
        with self.assertRaises(Exception):
            get_complete_student_info("99999")

def run_tests():
    # Redirect stdout to capture test results
    old_stdout = sys.stdout
    sys.stdout = captured_output = StringIO()
    
    # Create a test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestStudentServices)
    
    # Run the tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Restore stdout
    sys.stdout = old_stdout
    
    # Get the captured output
    output = captured_output.getvalue()
    
    # Print summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    print(f"Total tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\nFAILURES:")
        for test, trace in result.failures:
            print(f"  {test}: {trace}")
            
    if result.errors:
        print("\nERRORS:")
        for test, trace in result.errors:
            print(f"  {test}: {trace}")
            
    print("="*50)
    
    # Print the captured output
    print(output)
    
    # Return True if all tests passed, False otherwise
    return len(result.failures) == 0 and len(result.errors) == 0

if __name__ == "__main__":
    success = run_tests()
    if success:
        print("All tests passed successfully!")
    else:
        print("Some tests failed. Please check the output above.")