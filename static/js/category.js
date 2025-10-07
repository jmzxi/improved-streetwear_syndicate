document.addEventListener('DOMContentLoaded', () => {
    // --- Sidebar Toggle Elements ---\
    const toggleBtn = document.getElementById('toggleBtn');
    const sidebar = document.getElementById('sidebar');
    const container = document.querySelector('.container');
    
    // --- Add Form Elements ---\
    const showAddFormBtn = document.getElementById('showAddFormBtn');
    const addFormWrapper = document.getElementById('addFormWrapper');
    
    // --- Edit Form Elements ---\
    const editFormWrapper = document.getElementById('editFormWrapper');
    const editForm = document.getElementById('edit-category-form');
    const editCategoryNameDisplay = document.getElementById('edit-category-name-display');
    const editCategoryNameInput = document.getElementById('edit_category_name');
    const editCurrentImage = document.getElementById('edit-current-image');
    const editNoImageText = document.getElementById('edit-no-image-text');
    const editButtons = document.querySelectorAll('.edit-category-btn');

    // --- Cancel Buttons (Applies to both Add and Edit modals) ---\
    const cancelButtons = document.querySelectorAll('.cancel-button'); 

    // --- Sidebar Toggle Logic ---\
    if (toggleBtn && sidebar && container) {
        toggleBtn.addEventListener('click', () => {
            sidebar.classList.toggle('sidebar-open');
            toggleBtn.classList.toggle('sidebar-open');
            container.classList.toggle('sidebar-open');
        });
    }

    // --- Show Add Form Logic ---\
    if (showAddFormBtn && addFormWrapper) {
        showAddFormBtn.addEventListener('click', () => {
            addFormWrapper.classList.add('visible');
        });
    }
    
    // --- Cancel/Close Modal Logic ---\
    cancelButtons.forEach(button => {
        button.addEventListener('click', () => {
            // Find the closest wrapper (modal) and hide it
            const wrapper = button.closest('.form-overlay-wrapper');
            if (wrapper) {
                wrapper.classList.remove('visible');
            }
        });
    });

    // --- Edit Button Logic ---\
    editButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            e.preventDefault(); // Prevent the link from navigating

            const categoryId = button.getAttribute('data-id');
            // Find the table row containing the data attributes
            const row = button.closest('tr');
            
            if (row) {
                const categoryName = row.getAttribute('data-category-name');
                const imageUrl = row.getAttribute('data-image-url');
                
                // 1. Set the form's action URL dynamically
                // CORRECTED: Use the actual Flask route path. The route is /category/edit/<id>
                editForm.action = `/category/edit/${categoryId}`; 
                
                // 2. Populate text fields
                editCategoryNameDisplay.textContent = categoryName;
                editCategoryNameInput.value = categoryName;

                // 3. Handle image preview
                if (imageUrl && imageUrl !== 'None') { // Check for 'None' which might be passed from Jinja
                    editCurrentImage.src = imageUrl;
                    editCurrentImage.style.display = 'block';
                    editNoImageText.style.display = 'none';
                } else {
                    editCurrentImage.style.display = 'none';
                    editCurrentImage.src = '';
                    editNoImageText.style.display = 'inline';
                }

                // 4. Clear the file input in case the user closes/reopens without submitting
                document.getElementById('edit_category_image').value = '';

                // 5. Show the edit modal
                editFormWrapper.classList.add('visible');
            }
        });
    });
});
