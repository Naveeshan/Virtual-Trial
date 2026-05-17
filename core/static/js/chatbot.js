/* ==========================================================================
   Aura AI Floating Chatbot Simulator
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    const chatbotToggle = document.getElementById('chatbot-toggle');
    const chatbotWindow = document.getElementById('chatbot-window');
    const chatbotClose = document.getElementById('chatbot-close');
    const chatbotForm = document.getElementById('chatbot-form');
    const chatbotInput = document.getElementById('chatbot-input');
    const chatbotMessages = document.getElementById('chatbot-messages');

    if (!chatbotToggle || !chatbotWindow) return;

    // Toggle Chat Window
    chatbotToggle.addEventListener('click', () => {
        chatbotWindow.classList.toggle('d-none');
        scrollToBottom();
    });

    chatbotClose.addEventListener('click', () => {
        chatbotWindow.classList.add('d-none');
    });

    // Chat Form Submit
    chatbotForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const userText = chatbotInput.value.trim();
        if (!userText) return;

        // Append User Message
        appendMessage(userText, 'user');
        chatbotInput.value = '';

        // Simulate Bot Response with delay
        setTimeout(() => {
            const botResponse = generateBotResponse(userText);
            appendMessage(botResponse, 'bot');
        }, 800); // 800ms natural delay
    });

    // Append Bubble
    function appendMessage(text, sender) {
        const bubble = document.createElement('div');
        bubble.className = `chat-bubble ${sender}-message p-2 rounded-3 mb-2 small text-light align-self-${sender === 'user' ? 'end' : 'start'}`;
        bubble.style.maxWidth = '80%';
        bubble.innerHTML = text;
        
        chatbotMessages.appendChild(bubble);
        scrollToBottom();
    }

    // Scroll to Bottom Helper
    function scrollToBottom() {
        chatbotMessages.scrollTop = chatbotMessages.scrollHeight;
    }

    // Bot Response Logic (Keyphrase Regex Matching)
    function generateBotResponse(input) {
        const msg = input.toLowerCase();

        if (msg.includes('hello') || msg.includes('hi') || msg.includes('hey')) {
            return "Hello! How can I assist you with your virtual trial shopping experience today?";
        }
        if (msg.includes('try on') || msg.includes('trial') || msg.includes('camera') || msg.includes('webcam')) {
            return "To use the <strong>Virtual Try-On</strong>:<br>1. Head to our <strong>Try-On Studio</strong> tab.<br>2. Select your favorite item from the categories drawer.<br>3. Turn on your webcam or upload a clear selfie!<br>4. Drag, scale, and adjust the overlay to preview the fit!";
        }
        if (msg.includes('glasses') || msg.includes('eyewear') || msg.includes('sunglasses')) {
            return "Our collection features premium retro aviator sunglasses and luxury rimless eyewear. They are fully compatible with our drag-and-scale visual overlay studio!";
        }
        if (msg.includes('hat') || msg.includes('cap') || msg.includes('fedora')) {
            return "Yes! We have luxury fedora hats, summer woven straw caps, and stylish beanies. Try them on in the headwear tab inside the studio drawer.";
        }
        if (msg.includes('cart') || msg.includes('buy') || msg.includes('add')) {
            return "Adding items is easy! Just click the shopping bag icon on any card, or adjust the fit in the Try-On studio and click 'Add to Cart' directly from the workspace.";
        }
        if (msg.includes('wishlist') || msg.includes('heart') || msg.includes('save')) {
            return "You can like any item by tapping the heart icon on their description details page. Make sure you are signed in so your favorites save permanently!";
        }
        if (msg.includes('shipping') || msg.includes('delivery') || msg.includes('cost')) {
            return "Great news! We offer <strong>FREE shipping</strong> on all virtual trial order settlements. Delivery takes approximately 2-4 business days.";
        }
        if (msg.includes('checkout') || msg.includes('pay') || msg.includes('order')) {
            return "Once you have items in your shopping cart, head to the Checkout page, fill in your address, and enter simulated card credentials to test our transaction workflow!";
        }
        if (msg.includes('thank')) {
            return "You're very welcome! Let me know if you need help trying on more accessories.";
        }

        // Default Fallback Response
        return "I'm not sure I understand that query fully. You can ask me about 'webcam try on', 'glasses collections', 'shipping details', or 'how to checkout'!";
    }
});
