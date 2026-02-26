## Importing libraries and files
from crewai import Task

from .agents_fixed import financial_analyst, verifier, investment_advisor, risk_assessor
from .tools_fixed import read_pdf_content

## Fixed: Professional task with clear, specific requirements
## Fixed: Task that actually reads the PDF
from .tools_fixed import read_pdf_content

analyze_financial_document = Task(
    description=(
        "Read and analyze the document at path: {file_path}\n\n"
        "User's question: {query}\n\n"
        "IMPORTANT: First, read the actual content from the file using the read_pdf_content function.\n"
        "Then provide a detailed answer based on the ACTUAL content you read, not made-up information.\n\n"
        "Steps:\n"
        "1. Read the document content\n"
        "2. Analyze what the document actually contains\n"
        "3. Answer the user's specific question based on real content\n"
        "4. If it's not a financial document, analyze it as whatever type it actually is\n"
    ),

    expected_output=(
        "A detailed analysis based on the ACTUAL document content:\n\n"
        "1. Document Type: [What type of document this actually is]\n"
        "2. Main Content: [Summary of what's actually in the document]\n"
        "3. Answer to Query: [Direct answer to the user's question based on real content]\n"
        "4. Key Points: [Bullet points of actual information from the document]\n\n"
        "Base your response ONLY on what you actually read in the document."
    ),

    agent=financial_analyst,
    tools=[],
    async_execution=False,
)
## Fixed: Professional investment analysis task
investment_analysis = Task(
    description=(
        "Based on the financial document analysis, develop evidence-based investment recommendations.\n\n"
        "Your analysis should:\n"
        "1. Review the financial health and performance trends from the document\n"
        "2. Assess valuation metrics and compare to industry benchmarks\n"
        "3. Evaluate growth prospects and competitive advantages\n"
        "4. Consider market conditions and sector trends\n"
        "5. Identify investment opportunities aligned with different risk profiles\n"
        "6. Provide specific, actionable recommendations with clear rationale\n"
        "7. Address the user's query: {query}\n\n"
        "All recommendations must be supported by data and analysis."
    ),

    expected_output=(
        "INVESTMENT ANALYSIS REPORT\n\n"
        "1. INVESTMENT THESIS\n"
        "   - Clear statement of investment opportunity or concern\n"
        "   - Key supporting factors from financial analysis\n\n"
        "2. VALUATION ASSESSMENT\n"
        "   - Key valuation metrics (P/E, P/B, EV/EBITDA, etc.)\n"
        "   - Comparison to industry peers and historical averages\n"
        "   - Fair value assessment\n\n"
        "3. GROWTH PROSPECTS\n"
        "   - Revenue and earnings growth trajectory\n"
        "   - Market expansion opportunities\n"
        "   - Competitive advantages and moats\n\n"
        "4. INVESTMENT RECOMMENDATIONS\n"
        "   - Specific recommendation (Buy/Hold/Sell or equivalent)\n"
        "   - Target allocation percentages\n"
        "   - Time horizon considerations\n"
        "   - Suitable for different investor profiles (conservative, moderate, aggressive)\n\n"
        "5. ALTERNATIVE STRATEGIES\n"
        "   - Diversification recommendations\n"
        "   - Related investment opportunities\n"
        "   - Hedging considerations if applicable\n\n"
        "6. SUPPORTING DATA\n"
        "   - Cite specific financial metrics from the document\n"
        "   - Reference market research and industry data\n"
        "   - Include URLs to reputable financial sources\n\n"
        "Format: Professional investment memo with clear recommendations and supporting analysis."
    ),

    agent=investment_advisor,
    tools=[],
    async_execution=False,
)

## Fixed: Professional risk assessment task
risk_assessment = Task(
    description=(
        "Conduct a comprehensive risk assessment of the investment opportunity or financial position.\n\n"
        "Your assessment should:\n"
        "1. Identify all significant risk factors from the financial document\n"
        "2. Categorize risks (market risk, credit risk, operational risk, liquidity risk, etc.)\n"
        "3. Assess the probability and potential impact of each risk\n"
        "4. Evaluate risk mitigation strategies currently in place\n"
        "5. Recommend additional risk management measures\n"
        "6. Consider regulatory and compliance risks\n"
        "7. Address the user's query: {query}\n\n"
        "Base all assessments on evidence from the financial document and credible sources."
    ),

    expected_output=(
        "COMPREHENSIVE RISK ASSESSMENT REPORT\n\n"
        "1. RISK OVERVIEW\n"
        "   - Summary of key risk factors\n"
        "   - Overall risk rating (Low/Medium/High)\n\n"
        "2. MARKET RISKS\n"
        "   - Industry and competitive risks\n"
        "   - Economic and market volatility\n"
        "   - Regulatory and policy risks\n"
        "   - Impact assessment and probability\n\n"
        "3. FINANCIAL RISKS\n"
        "   - Liquidity risk assessment\n"
        "   - Credit and counterparty risks\n"
        "   - Leverage and debt service risks\n"
        "   - Currency and interest rate exposure\n\n"
        "4. OPERATIONAL RISKS\n"
        "   - Supply chain and operational disruptions\n"
        "   - Key person and management risks\n"
        "   - Technology and cybersecurity risks\n\n"
        "5. RISK QUANTIFICATION\n"
        "   - Probability assessment for each major risk\n"
        "   - Potential financial impact estimates\n"
        "   - Risk matrix or scoring system\n\n"
        "6. RISK MITIGATION STRATEGIES\n"
        "   - Current risk management measures\n"
        "   - Recommended additional controls\n"
        "   - Hedging strategies where applicable\n"
        "   - Monitoring and review recommendations\n\n"
        "7. STRESS SCENARIOS\n"
        "   - Best case, base case, worst case scenarios\n"
        "   - Impact on financial performance under each scenario\n\n"
        "8. SUPPORTING EVIDENCE\n"
        "   - Citations from financial document\n"
        "   - Industry research and risk assessments\n"
        "   - URLs to relevant sources\n\n"
        "Format: Professional risk assessment with quantified risk factors and actionable mitigation strategies."
    ),

    agent=risk_assessor,
    tools=[],
    async_execution=False,
)

## Fixed: Professional verification task
verification = Task(
    description=(
        "Verify the authenticity, completeness, and quality of the financial document.\n\n"
        "Your verification should:\n"
        "1. Confirm the document is a legitimate financial report\n"
        "2. Check for standard financial statement components\n"
        "3. Verify data consistency across different sections\n"
        "4. Identify any missing information or irregularities\n"
        "5. Assess compliance with financial reporting standards\n"
        "6. Flag any concerns about data quality or authenticity\n"
        "7. Provide a verification status and confidence level\n\n"
        "Be thorough and objective in your assessment."
    ),

    expected_output=(
        "DOCUMENT VERIFICATION REPORT\n\n"
        "1. VERIFICATION STATUS\n"
        "   - Overall status (Verified/Unverified/Needs Review)\n"
        "   - Confidence level in document authenticity\n\n"
        "2. DOCUMENT CHARACTERISTICS\n"
        "   - Document type and format\n"
        "   - Reporting period and date\n"
        "   - Issuing organization\n"
        "   - Document completeness assessment\n\n"
        "3. COMPLIANCE CHECK\n"
        "   - Adherence to reporting standards (GAAP/IFRS)\n"
        "   - Required disclosures present\n"
        "   - Regulatory filing requirements met\n\n"
        "4. DATA QUALITY ASSESSMENT\n"
        "   - Internal consistency of data\n"
        "   - Cross-referencing of figures\n"
        "   - Identification of any discrepancies\n\n"
        "5. CONCERNS OR FLAGS\n"
        "   - Any irregularities identified\n"
        "   - Missing information\n"
        "   - Areas requiring additional verification\n\n"
        "6. RECOMMENDATIONS\n"
        "   - Additional verification steps if needed\n"
        "   - Confidence level for proceeding with analysis\n\n"
        "Format: Structured verification report with clear status and findings."
    ),

    agent=verifier,
    tools=[],
    async_execution=False
)
