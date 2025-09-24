"""
Utility functions for CodeMentor AI
"""

import json
from typing import List, Dict, Any

def generate_educational_feedback(analysis: Dict[str, Any], skill_level: int) -> List[str]:
    """Generate personalized educational feedback"""
    feedback = []

    # If backend flagged content as non-code/jargon, show appropriate guidance
    code_quality = analysis.get('code_quality', {}) if isinstance(analysis, dict) else {}
    if code_quality.get('is_jargon'):
        return [
            "This doesn't look like valid code for the selected language.",
            "Start with a simple snippet (e.g., a print statement or a small function).",
            "Then click Smart Analysis again to get targeted feedback."
        ]
    
    if analysis.get('has_errors'):
        if skill_level <= 2:
            feedback.append("Don't worry about errors - they're part of learning! Let's fix them step by step.")
        elif skill_level <= 5:
            feedback.append("Good effort! These errors are common. Let's understand why they happen.")
        else:
            feedback.append("These are subtle issues. Great opportunity to deepen your understanding.")
    else:
        if skill_level <= 2:
            feedback.append("Excellent! Your code has no syntax errors. You're making great progress!")
        elif skill_level <= 5:
            feedback.append("Well done! Clean code with no errors. Ready for the next challenge?")
        else:
            feedback.append("Perfect syntax! Consider optimizing for performance and readability.")
    
    complexity = analysis.get('complexity', 'medium')
    if complexity == 'beginner' and skill_level > 3:
        feedback.append("Try adding more complex logic like loops or functions to challenge yourself.")
    elif complexity == 'advanced' and skill_level <= 2:
        feedback.append("This is complex code! Break it into smaller functions for easier understanding.")
    
    return feedback

def generate_next_steps(analysis: Dict[str, Any]) -> List[str]:
    """Generate next learning steps"""
    steps = []
    
    error_types = [error.get('type', '') for error in analysis.get('errors', [])]
    
    if 'syntax' in error_types:
        steps.append("Practice basic Python syntax with simple exercises")
        steps.append("Review Python documentation on control structures")
    
    if 'logic' in error_types:
        steps.append("Study the difference between assignment and comparison operators")
        steps.append("Practice writing conditional statements")
    
    if not analysis.get('has_errors'):
        steps.append("Try adding input validation to make your code more robust")
        steps.append("Experiment with different data types and operations")
        steps.append("Add comments to explain your code logic")
    
    if len(steps) == 0:
        steps.append("Keep practicing with more challenging problems")
        steps.append("Explore Python libraries and advanced features")
    
    return steps[:3]

def calculate_user_progress(submissions_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate user progress metrics"""
    if not submissions_data:
        return {
            'skill_level': 1,
            'success_rate': 0,
            'improvement_trend': 'stable',
            'strengths': [],
            'areas_for_improvement': []
        }
    
    # Calculate success rate
    total_submissions = len(submissions_data)
    successful_submissions = sum(1 for s in submissions_data if not s.get('has_errors', True))
    success_rate = (successful_submissions / total_submissions) * 100 if total_submissions > 0 else 0
    
    # Calculate skill level
    skill_level = min(10, max(1, (total_submissions // 3) + (success_rate // 20)))
    
    # Analyze trend
    if total_submissions >= 10:
        recent_success = sum(1 for s in submissions_data[-5:] if not s.get('has_errors', True))
        previous_success = sum(1 for s in submissions_data[-10:-5] if not s.get('has_errors', True))
        
        if recent_success > previous_success:
            trend = 'improving'
        elif recent_success < previous_success:
            trend = 'declining'
        else:
            trend = 'stable'
    else:
        trend = 'stable'
    
    # Identify strengths and areas for improvement
    error_types = {}
    for submission in submissions_data:
        analysis = submission.get('analysis', {})
        if isinstance(analysis, str):
            try:
                analysis = json.loads(analysis)
            except:
                continue
        
        for error in analysis.get('errors', []):
            error_type = error.get('type', 'unknown')
            error_types[error_type] = error_types.get(error_type, 0) + 1
    
    # Most common errors are areas for improvement
    areas_for_improvement = sorted(error_types.items(), key=lambda x: x[1], reverse=True)[:3]
    areas_for_improvement = [area[0] for area in areas_for_improvement]
    
    # Strengths are areas with fewer errors
    all_possible_areas = ['syntax', 'logic', 'style', 'structure']
    strengths = [area for area in all_possible_areas if area not in areas_for_improvement]
    
    return {
        'skill_level': skill_level,
        'success_rate': round(success_rate, 1),
        'improvement_trend': trend,
        'strengths': strengths[:3],
        'areas_for_improvement': areas_for_improvement
    }