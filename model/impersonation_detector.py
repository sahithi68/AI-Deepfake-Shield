import re

def evaluate_identity_impersonation_risk(media_analysis_result, target_identity=None, context_info=None):
    """
    Evaluates identity impersonation risk by separating legitimate AI content
    (business promotions, marketing avatars, commercial voiceovers)
    from malicious deepfakes and unauthorized identity misuse.
    """
    prediction = media_analysis_result.get('prediction', 'REAL')
    manip_prob = media_analysis_result.get('manipulation_probability', 0.0)
    face_count = media_analysis_result.get('face_count', 0)
    media_type = media_analysis_result.get('media_type', 'image')
    details = media_analysis_result.get('details', {})
    
    reasons = []
    
    # 1. Detect Business / Commercial / Marketing Context Keywords
    search_text = f"{target_identity or ''} {context_info or ''} {details.get('filename', '')}".lower()
    promo_keywords = ['promo', 'promotion', 'ad', 'marketing', 'business', 'commercial', 'product', 
                      'announcement', 'presentation', 'demo', 'tutorial', 'brand', 'company', 'official',
                      'avatar', 'presenter', 'explainer', 'service', 'corporate']
    
    is_business_promo = any(kw in search_text for kw in promo_keywords)

    # 2. Check if a specific target individual is specified for impersonation inspection
    has_target_person = bool(target_identity and target_identity.strip() and not is_business_promo)

    risk_score = 0.0

    if prediction in ['AI_GENERATED', 'MANIPULATED', 'SYNTHETIC']:
        reasons.append("AI media synthesis signatures detected in content stream")
        
        if is_business_promo:
            reasons.append("Commercial/Business promotional context identified (legitimate marketing avatar or voiceover)")
            risk_score += 15.0 # Low risk for business promo AI
        elif has_target_person:
            reasons.append(f"Target individual specified for inspection: '{target_identity.strip()}'")
            reasons.append("AI synthesized media combined with targeted identity poses high impersonation risk")
            risk_score += 70.0
        else:
            if face_count > 0:
                reasons.append(f"{face_count} face region(s) identified in synthetic video stream")
                risk_score += 45.0
            else:
                reasons.append("Synthetic audio/visual content without targeted identity context")
                risk_score += 25.0
    else:
        reasons.append("Authentic human media stream; standard baseline baseline integrity")

    # Final Impersonation Risk Classification
    if risk_score >= 60.0:
        level = 'HIGH'
    elif risk_score >= 30.0:
        level = 'MEDIUM'
    else:
        level = 'LOW'

    return {
        'identity_risk': level,
        'impersonation_score': float(round(min(100.0, risk_score), 1)),
        'is_business_promo': is_business_promo,
        'has_target_person': has_target_person,
        'reasons': reasons,
        'target_identity': target_identity.strip() if target_identity else None
    }
