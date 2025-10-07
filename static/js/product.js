//this is the product.js file

document.addEventListener('DOMContentLoaded', () => {
    // --- Modal Elements ---
    const productFormOverlay = document.getElementById('productFormOverlay');
    const formContainer = document.getElementById('productFormContainer');
    const cancelBtn = document.getElementById('cancelBtn');
    const productForm = document.getElementById('productForm');
    const formTitle = document.getElementById('formTitle');
    
    // --- Form Fields ---
    const productIdField = document.getElementById('product_id');
    const productNameField = document.getElementById('product_name');
    const categoryField = document.getElementById('product_category');
    const stocksField = document.getElementById('product_stocks');
    const sizeField = document.getElementById('product_size');
    const priceField = document.getElementById('product_price');
    const imageField = document.getElementById('product_image');
    const imagePreview = document.getElementById('currentImagePreview');

    // --- Buttons ---
    const showAddProductFormBtn = document.getElementById('showAddProductFormBtn');
    const editProductBtns = document.querySelectorAll('.edit-product-btn');

    // --- Modal Logic ---
    const showOverlay = () => {
        productFormOverlay.classList.add('visible');
        document.body.style.overflow = 'hidden';
    };

    const hideOverlay = () => {
        productFormOverlay.classList.remove('visible');
        document.body.style.overflow = '';
    };

    // --- Event Listeners ---

    // Show overlay for ADDING a product
    if (showAddProductFormBtn) {
        showAddProductFormBtn.addEventListener('click', () => {
            // 1. Reset the form to clear any previous data
            productForm.reset(); 
            
            // 2. Set form for 'Add' mode
            formTitle.textContent = 'Add New Product';
            productForm.action = '/products/add'; // Set action URL for adding
            productIdField.value = ''; // Ensure hidden ID is empty
            imagePreview.innerHTML = ''; // Clear image preview

            // 3. Show the form
            showOverlay();
        });
    }

    // Show overlay for EDITING a product
    editProductBtns.forEach(button => {
        button.addEventListener('click', () => {
            // 1. Get data from the button's data attributes
            const id = button.dataset.id;
            const name = button.dataset.name;
            const category = button.dataset.category;
            const stocks = button.dataset.stocks;
            const size = button.dataset.size;
            const price = button.dataset.price;
            const photo = button.dataset.photo;

            // 2. Set form for 'Edit' mode
            formTitle.textContent = 'Edit Product';
            productForm.action = `/products/edit/${id}`; // Set action URL with product ID

            // 3. Populate the form fields with the product data
            productIdField.value = id;
            productNameField.value = name;
            categoryField.value = category;
            stocksField.value = stocks;
            sizeField.value = size;
            priceField.value = price;
            
            // 4. Show current image if it exists
            imagePreview.innerHTML = ''; // Clear previous preview
            if (photo) {
                // The src path must match how files are served from your static folder
                imagePreview.innerHTML = `
                    <p style="font-size: 0.8rem; color: #666; margin-bottom: 5px;">Current Image:</p>
                    <img src="/static/uploads/${photo}" alt="${name}" style="width:100px;height:100px;object-fit:cover;border-radius:8px;">
                `;
            }

            // 5. Show the form
            showOverlay();
        });
    });


    // --- Generic Modal Closing ---

    // Hide overlay on Cancel button click
    if (cancelBtn) {
        cancelBtn.addEventListener('click', hideOverlay);
    }

    // Hide overlay when clicking outside the form
    if (productFormOverlay) {
        productFormOverlay.addEventListener('click', (event) => {
            if (event.target === productFormOverlay) {
                hideOverlay();
            }
        });
    }

    // Hide overlay on Escape key press
    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && productFormOverlay.classList.contains('visible')) {
            hideOverlay();
        }
    });
});
