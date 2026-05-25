/**
 * PitchDeck.js
 * Handles the visual presentation of startup analysis
 */

class PitchDeck {
    constructor() {
        this.currentSlide = 0;
        this.slides = [];
        this.data = null;

        this.elements = {
            modal: document.getElementById('deckModal'),
            container: document.getElementById('slideContainer'),
            close: document.getElementById('closeDeck'),
            prev: document.getElementById('prevSlide'),
            next: document.getElementById('nextSlide'),
            number: document.getElementById('slideNumber'),
            trigger: document.getElementById('viewPitchDeck')
        };

        this.init();
    }

    init() {
        if (this.elements.trigger) {
            this.elements.trigger.onclick = () => this.show();
        }
        if (this.elements.close) {
            this.elements.close.onclick = () => this.hide();
        }
        if (this.elements.prev) {
            this.elements.prev.onclick = () => this.move(-1);
        }
        if (this.elements.next) {
            this.elements.next.onclick = () => this.move(1);
        }
    }

    setData(analysisText, brandData, financials) {
        this.data = { text: analysisText, brand: brandData, finance: financials };
        this.generateSlides();
    }

    generateSlides() {
        const brandName = this.data.brand?.name_suggestions?.[0] || "Startup X";

        this.slides = [
            {
                title: brandName,
                content: `<p>${this.data.brand?.logo_concept || 'Revolutionizing the industry with AI.'}</p>`,
                color: this.data.brand?.color_palette?.[0]
            },
            {
                title: "The Problem",
                content: "<p>Identifying the critical pain point in the market.</p>"
            },
            {
                title: "The Solution",
                content: `<p>A unique approach to solving ${brandName}'s target customer needs.</p>`
            },
            {
                title: "Business Model",
                content: "<p>Visualizing the core value delivery through the BMC.</p>"
            },
            {
                title: "Market Opportunity",
                content: "<p>Mapping the competitive landscape and growth potential.</p>"
            },
            {
                title: "Financial Outlook",
                content: `<p>Projected revenue growth over the next 6 months.</p>`
            },
            {
                title: "The Ask",
                content: "<p>Join us in building the future of this venture.</p>"
            }
        ];
    }

    show() {
        if (!this.data) return alert("Run analysis first!");
        this.currentSlide = 0;
        this.renderSlide();
        this.elements.modal.hidden = false;
        this.elements.modal.classList.remove('hidden'); // just in case
    }

    hide() {
        this.elements.modal.hidden = true;
    }

    move(dir) {
        this.currentSlide = (this.currentSlide + dir + this.slides.length) % this.slides.length;
        this.renderSlide();
    }

    renderSlide() {
        const slide = this.slides[this.currentSlide];
        this.elements.container.innerHTML = `
            <div class="slide">
                <h2 style="background: linear-gradient(135deg, ${slide.color || '#3b82f6'}, #1d4ed8); -webkit-background-clip: text;">${slide.title}</h2>
                ${slide.content}
            </div>
        `;
        this.elements.number.innerText = `Slide ${this.currentSlide + 1} / ${this.slides.length}`;
    }
}

// Global instance
window.pitchDeck = new PitchDeck();
