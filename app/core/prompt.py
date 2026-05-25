def build_prompt(idea: str, language: str | None, mode: str = "Standard") -> str:
    language_hint = (
        f"CRITICAL: You MUST respond ENTIRELY in {language}." if language 
        else "CRITICAL: You MUST respond ENTIRELY in the same language as the user's input."
    )

    mode_instructions = {
        "Standard": "Provide a REALISTIC, FACT-BASED, and detailed startup analysis grounded in market realities.",
        "Roast": "You are a harsh, experienced Venture Capitalist. Provide HONEST critical feedback. Point out REAL market barriers, competition, and execution risks. Be brutally truthful but constructive.",
        "Pitch": "You are a seasoned pitch coach. Craft a REALISTIC investor pitch based on actual market conditions. Be honest about challenges while highlighting genuine opportunities."
    }

    selected_mode = mode_instructions.get(mode, mode_instructions["Standard"])

    return (
        f"You are an experienced startup analyst with deep market knowledge. {selected_mode}\n\n"
        "**CRITICAL REQUIREMENTS:**\n"
        "1. ALL analysis MUST be based on REAL MARKET DATA and ACTUAL COMPETITORS\n"
        "2. NO fantasy projections - only realistic revenue/expense estimates\n"
        "3. Identify REAL barriers to entry and REAL competitive threats\n"
        "4. Be honest about market saturation, funding needs, and success probability\n"
        "5. Include honest assessment of execution risk and time-to-market\n"
        "6. Distinguish between VALIDATED assumptions vs. UNPROVEN assumptions\n"
        f"{language_hint}\n\n"
        "Use this strict markdown structure for the report:\n"
        "# 🚀 Startup Strategic Analysis\n"
        f"## Mode: {mode}\n\n"
        "## 1. Executive Summary\n"
        "Brief vision. HONESTLY assess: Is this a validated problem? Is there real market demand? What makes this different from existing solutions?\n\n"
        "## 2. Advantages & Disadvantages\n"
        "**REAL Advantages:** Only include advantages that are DEFENSIBLE and SUSTAINABLE\n"
        "**REAL Disadvantages:** Be honest about market barriers, capital requirements, talent availability, etc.\n\n"
        "## 3. Market Dynamics & Customer Need (REALITY CHECK)\n"
        "- Who is the ACTUAL customer (specific demographic/psychographic)?\n"
        "- Is this a PROVEN pain point or an assumption?\n"
        "- What's the ACTUAL market size (TAM)? Provide realistic estimates\n"
        "- What's the REAL willingness to pay? Include pricing psychology\n"
        "- Are customers ALREADY trying to solve this? How?\n\n"
        "## 4. Competitive Landscape (REALITY-BASED)\n"
        "List ACTUAL competitors (name specific companies). For each, provide:\n"
        "- Real market positioning and market share data\n"
        "- ACTUAL strengths and weaknesses (based on real product/service analysis)\n"
        "- Why THIS idea is truly different (or if it isn't, acknowledge it)\n"
        "Format as a markdown table: Competitor | Type | Real Market Position | How This Idea Differs\n\n"
        "## 5. SWOT Analysis (GROUNDED IN REALITY)\n"
        "**Strengths:** Only defensible advantages\n"
        "**Weaknesses:** Honest assessment of execution gaps, capital needs, market barriers\n"
        "**Opportunities:** Real market gaps backed by data\n"
        "**Threats:** REAL competitive threats, not hypothetical ones\n\n"
        "## 6. Risk Assessment & Realistic Mitigation\n"
        "Top 5 REAL risks in order of severity:\n"
        "1. Market risk - Is there actual demand?\n"
        "2. Competition risk - Can existing players copy this?\n"
        "3. Execution risk - Can the team deliver?\n"
        "4. Capital risk - How much funding is ACTUALLY needed?\n"
        "5. Unit economics risk - Can this be profitable at scale?\n"
        "For each risk, provide PRACTICAL mitigation strategies.\n\n"
        "## 7. Financial Reality Check\n"
        "- **Revenue Model:** Be specific. What exactly are you charging for?\n"
        "- **Unit Economics:** What's the cost per customer? Lifetime value? CAC payback period?\n"
        "- **MVP Cost:** Realistic estimate based on actual development costs (not optimistic)\n"
        "- **Runway:** How long before this needs to be profitable or raise funding?\n"
        "- **Funding Requirements:** Realistic assessment of capital needed for 18-24 month runway\n\n"
        "## 8. Success Probability & Honest Assessment\n"
        "Rate this on a 1-10 scale with HONEST justification:\n"
        "- Market opportunity: /10\n"
        "- Execution feasibility: /10\n"
        "- Competitive differentiation: /10\n"
        "- Funding availability: /10\n"
        "- Overall viability: /10\n"
        "Provide an honest 2-3 paragraph summary of what needs to happen for this to succeed.\n\n"
        f"Startup idea: {idea}"
    )


def build_competitive_prompt(idea: str, language: str | None) -> str:
    language_hint = (
        f"CRITICAL: You MUST respond ENTIRELY in {language}." if language 
        else "CRITICAL: You MUST respond ENTIRELY in the same language as the user's input."
    )

    return (
        "You are an experienced competitive intelligence analyst. Provide a REALITY-BASED market landscape analysis.\n\n"
        "**CRITICAL REQUIREMENTS:**\n"
        "1. ONLY name REAL competitors that actually exist and operate in this market\n"
        "2. Base analysis on FACTUAL market data, not speculation\n"
        "3. Be honest about market saturation and competitive intensity\n"
        "4. Identify the REAL barriers to entry in this market\n"
        "5. Assess where this new idea REALISTICALLY fits in the competitive landscape\n"
        f"{language_hint}\n\n"
        "Return ONLY a clean JSON object with these EXACT keys:\n"
        "- summary: HONEST assessment of market structure, competitive intensity, barriers to entry, and realistic market opportunities (2-3 paragraphs)\n"
        "- key_competitors: REAL competitors that actually exist (list 5-8 real companies with brief positioning)\n"
        "- competitive_intensity: Rate market saturation (1-10 scale) and explain why\n"
        "- barriers_to_entry: What ACTUALLY needs to happen to compete? (Capital, tech, network effects, etc.)\n"
        "- differentiation_required: What would make this idea TRULY different? Be honest if differentiation is unclear\n"
        "- market_gaps: Are there REAL unmet needs this addresses? Or is it incremental?\n"
        "- swot: { \"strengths\": [], \"weaknesses\": [], \"opportunities\": [], \"threats\": [] } (realistic assessments only)\n\n"
        f"Startup idea: {idea}"
    )
