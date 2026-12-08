def calculate_risk_score(analysis_result, impersonation_result):
    """
    Context-Aware Unified Risk Engine:
    Separates AI Generation Detection from Malicious Security Risk Scoring.
    
    Legitimate AI business promotions/marketing content are classified as:
    - AI Authenticity: AI GENERATED (BUSINESS / PROMOTIONAL)
    - Verdict: NOT RISKY (SAFE BUSINESS AI)
    - Risk Percentage: LOW (15 - 25%)
    
    Malicious AI deepfakes and targeted identity impersonations are classified as:
    - AI Authenticity: AI GENERATED (DEEPFAKE / SYNTHETIC)
    - Verdict: RISKY (MALICIOUS DEEPFAKE)
    - Risk Percentage: HIGH (75 - 95%)
    """
    manip_prob = analysis_result.get('manipulation_probability', 0.0)
    prediction = analysis_result.get('prediction', 'REAL')
    face_count = analysis_result.get('face_count', 0)
    signals = analysis_result.get('signals', [])
    
    identity_risk = impersonation_result.get('identity_risk', 'LOW')
    is_business_promo = impersonation_result.get('is_business_promo', False)
    has_target_person = impersonation_result.get('has_target_person', False)

    is_ai_generated = prediction in ['AI_GENERATED', 'MANIPULATED', 'SYNTHETIC'] or manip_prob >= 45.0

    if is_ai_generated:
        if is_business_promo and not has_target_person:
            ai_status_text = "AI GENERATED (BUSINESS / PROMOTIONAL)"
            final_score = 22 # Low risk score for legitimate promotional AI
            level = 'LOW'
            color = '#10b981' # Green
            is_risky = False
            verdict_label = "NOT RISKY (SAFE BUSINESS AI)"
        else:
            ai_status_text = "AI GENERATED (DEEPFAKE / SYNTHETIC)"
            final_score = int(round(min(98.0, max(75.0, manip_prob + (20.0 if has_target_person else 0.0)))))
            if final_score >= 80:
                level = 'CRITICAL'
                color = '#ef4444' # Red
            else:
                level = 'HIGH'
                color = '#f97316' # Orange
            is_risky = True
            verdict_label = "RISKY (MALICIOUS DEEPFAKE)"
    else:
        ai_status_text = "AUTHENTIC / HUMAN MEDIA"
        final_score = int(round(min(25.0, max(5.0, manip_prob * 0.3))))
        level = 'LOW'
        color = '#10b981' # Green
        is_risky = False
        verdict_label = "NOT RISKY (AUTHENTIC MEDIA)"

    # Diagnostic Summary Generation
    summary_bullets = []
    summary_bullets.append(f"AI Detection Status: {ai_status_text}")
    summary_bullets.append(f"Security Verdict: {verdict_label}")
    summary_bullets.append(f"Evaluated Risk Percentage: {final_score}% ({level} Risk)")
    
    if is_business_promo:
        summary_bullets.append("Context Analysis: Identified as commercial business promotion / marketing AI avatar")
    elif has_target_person:
        summary_bullets.append(f"Context Analysis: Targeted identity impersonation concern flagged for inspection")

    high_impact_count = sum(1 for s in signals if s.get('impact') == 'HIGH')
    if high_impact_count > 0:
        summary_bullets.append(f"{high_impact_count} high-severity forensic signal(s) detected")

    return {
        'risk_score': final_score,
        'risk_level': level,
        'color': color,
        'is_ai_generated': is_ai_generated,
        'ai_status_text': ai_status_text,
        'is_risky': is_risky,
        'verdict_label': verdict_label,
        'summary': summary_bullets
    }
