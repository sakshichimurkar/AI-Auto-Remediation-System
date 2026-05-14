# auto_remediation.py
# AI-Powered Auto-Remediation System

import psutil
import subprocess
import time
import json
import datetime
import random
from collections import deque


class ProblemDetector:
    """
    This class finds problems on your computer
    Like a doctor checking for symptoms
    """
    
    def __init__(self):
        """Setup when we create a detector"""
        self.problems = []
    
    def detect_all(self):
        """Run ALL detection checks"""
        problems = []
        
        # Check CPU usage
        cpu_issues = self.check_cpu()
        if cpu_issues:
            problems.extend(cpu_issues)
        
        # Check Memory usage
        memory_issues = self.check_memory()
        if memory_issues:
            problems.extend(memory_issues)
        
        # Check Disk usage
        disk_issues = self.check_disk()
        if disk_issues:
            problems.extend(disk_issues)
        
        # Check Processes
        process_issues = self.check_processes()
        if process_issues:
            problems.extend(process_issues)
        
        return problems
    
    def check_cpu(self, threshold=80):
        """
        Check if CPU is too high
        threshold=80 means alert if CPU > 80%
        """
        # Get current CPU percentage
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # If CPU is above threshold, create an alert
        if cpu_percent > threshold:
            return [{
                'type': 'high_cpu',
                'severity': 'high',
                'details': f'CPU usage is {cpu_percent}% (threshold: {threshold}%)',
                'value': cpu_percent,
                'timestamp': datetime.datetime.now()
            }]
        return []  # No problem found
    
    def check_memory(self, threshold=85):
        """Check if memory usage is too high"""
        memory = psutil.virtual_memory()
        
        if memory.percent > threshold:
            return [{
                'type': 'high_memory',
                'severity': 'high',
                'details': f'Memory usage is {memory.percent}% (threshold: {threshold}%)',
                'value': memory.percent,
                'used_gb': memory.used / (1024**3),
                'total_gb': memory.total / (1024**3),
                'timestamp': datetime.datetime.now()
            }]
        return []
    
    def check_disk(self, threshold=85):
        """Check if disk space is running out"""
        disk = psutil.disk_usage('/')
        
        if disk.percent > threshold:
            return [{
                'type': 'high_disk',
                'severity': 'medium',
                'details': f'Disk usage is {disk.percent}% (threshold: {threshold}%)',
                'value': disk.percent,
                'free_gb': disk.free / (1024**3),
                'timestamp': datetime.datetime.now()
            }]
        return []
    
    def check_processes(self):
        """Check for problematic processes"""
        issues = []
        
        # Loop through all running processes
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                cpu = proc.info.get('cpu_percent', 0)
                
                # If a single process uses >90% CPU
                if cpu > 90:
                    issues.append({
                        'type': 'high_cpu_process',
                        'severity': 'medium',
                        'details': f'Process {proc.info["name"]} (PID: {proc.info["pid"]}) using {cpu}% CPU',
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'cpu': cpu,
                        'timestamp': datetime.datetime.now()
                    })
            except:
                pass  # Skip processes we can't access
        
        return issues


class AIAnalyzer:
    """
    This "AI" decides what to do about problems
    In real systems, this would use actual AI (like ChatGPT)
    Here we simulate AI with rules
    """
    
    def __init__(self):
        # Knowledge base: problems and their solutions
        self.knowledge_base = {
            'high_cpu': {
                'analysis': 'CPU usage is high, possibly due to runaway processes',
                'solutions': [
                    'kill_top_processes',
                    'limit_process_cpu',
                    'scale_up_resources'
                ],
                'explanation': 'The system is overloaded. Best action: stop CPU-intensive processes.'
            },
            'high_memory': {
                'analysis': 'Memory usage is critical, system may crash',
                'solutions': [
                    'kill_largest_processes',
                    'clear_caches',
                    'restart_services'
                ],
                'explanation': 'Memory is running out. Best action: free up memory by killing large processes.'
            },
            'high_disk': {
                'analysis': 'Disk space is low, system may stop working',
                'solutions': [
                    'clean_logs',
                    'remove_temp_files',
                    'archive_old_files'
                ],
                'explanation': 'When disk is full, nothing can write to disk. Best action: clean old files.'
            },
            'high_cpu_process': {
                'analysis': 'A specific process is consuming excessive CPU',
                'solutions': [
                    'kill_process',
                    'restart_process',
                    'reduce_process_priority'
                ],
                'explanation': 'One process is using too much CPU. Best action: kill that process.'
            }
        }
    
    def analyze(self, problems):
        """
        Analyze problems and decide what to do
        Returns a decision with confidence score
        """
        if not problems:
            return {'action': 'none', 'explanation': 'No problems detected'}
        
        # Find the most severe problem
        severity_order = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
        most_severe = max(problems, key=lambda p: severity_order.get(p['severity'], 0))
        
        problem_type = most_severe['type']
        
        # Look up solution in knowledge base
        if problem_type in self.knowledge_base:
            kb = self.knowledge_base[problem_type]
            
            # Pick the first solution (in real AI, this would be intelligent)
            best_solution = kb['solutions'][0]
            
            # Simulate AI confidence (70-95% sure)
            confidence = random.uniform(0.7, 0.95)
            
            return {
                'action': best_solution,
                'explanation': kb['explanation'],
                'analysis': kb['analysis'],
                'problem': most_severe,
                'confidence': confidence
            }
        
        return {
            'action': 'log_only',
            'explanation': 'Unknown problem type, logging for manual review',
            'problem': most_severe
        }


class RemediationEngine:
    """
    This class ACTUALLY fixes the problems
    It's the "hands" that do the work
    """
    
    def __init__(self):
        self.actions_taken = []  # Record of everything we did
        self.dry_run = False     # If True, just pretend (for testing)
    
    def remediate(self, action, problem):
        """
        Execute the fix for the problem
        """
        print(f"\n🔧 EXECUTING: {action}")
        
        result = {
            'action': action,
            'problem': problem,
            'success': False,
            'timestamp': datetime.datetime.now(),
            'details': []
        }
        
        # If dry run, just pretend
        if self.dry_run:
            result['success'] = True
            result['details'].append(f"[TEST MODE] Would have executed: {action}")
            self.actions_taken.append(result)
            return result
        
        # Actually fix the problem
        try:
            if action == 'kill_top_processes':
                result = self._kill_top_processes(result)
            
            elif action == 'kill_largest_processes':
                result = self._kill_largest_processes(result)
            
            elif action == 'clear_caches':
                result = self._clear_caches(result)
            
            elif action == 'clean_logs':
                result = self._clean_logs(result)
            
            elif action == 'kill_process':
                if 'pid' in problem:
                    result = self._kill_specific_process(problem['pid'], result)
            
            else:
                result['details'].append(f"No handler for: {action}")
                result['success'] = False
        
        except Exception as e:
            result['success'] = False
            result['details'].append(f"Error: {str(e)}")
        
        self.actions_taken.append(result)
        
        if result['success']:
            print(f"  ✅ Fix applied successfully!")
        else:
            print(f"  ❌ Fix failed: {result['details']}")
        
        return result
    
    def _kill_top_processes(self, result):
        """Kill processes using the most CPU"""
        processes = []
        
        # Find processes using lots of CPU
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
            try:
                cpu = proc.info.get('cpu_percent', 0)
                if cpu > 10:  # Using more than 10% CPU
                    processes.append((cpu, proc))
            except:
                pass
        
        # Sort so highest CPU comes first
        processes.sort(reverse=True)
        killed = 0
        
        # Kill top 3 processes
        for cpu, proc in processes[:3]:
            try:
                proc.terminate()  # Ask process to stop nicely
                result['details'].append(f"Killed {proc.info['name']} (PID: {proc.info['pid']}, CPU: {cpu}%)")
                killed += 1
                time.sleep(1)
            except:
                pass
        
        result['success'] = killed > 0
        return result
    
    def _kill_largest_processes(self, result):
        """Kill processes using the most memory"""
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'memory_percent']):
            try:
                memory = proc.info.get('memory_percent', 0)
                if memory > 5:  # Using more than 5% memory
                    processes.append((memory, proc))
            except:
                pass
        
        processes.sort(reverse=True)
        killed = 0
        
        for memory, proc in processes[:3]:
            try:
                proc.terminate()
                result['details'].append(f"Killed {proc.info['name']} (PID: {proc.info['pid']}, Memory: {memory:.1f}%)")
                killed += 1
                time.sleep(1)
            except:
                pass
        
        result['success'] = killed > 0
        return result
    
    def _clear_caches(self, result):
        """Clear system caches (Linux/Mac only)"""
        try:
            # Linux command to clear memory cache
            subprocess.run(['sync'], check=True)
            subprocess.run(['sudo', 'sh', '-c', 'echo 3 > /proc/sys/vm/drop_caches'], check=False)
            result['details'].append("Cleared system cache")
            result['success'] = True
        except Exception as e:
            result['details'].append(f"Failed to clear cache: {e}")
            result['success'] = False
        return result
    
    def _clean_logs(self, result):
        """Delete old log files"""
        try:
            # Delete log files older than 7 days
            subprocess.run(['find', '/var/log', '-name', '*.log', '-mtime', '+7', '-delete'], check=False)
            result['details'].append("Cleaned log files older than 7 days")
            result['success'] = True
        except Exception as e:
            result['details'].append(f"Failed to clean logs: {e}")
            result['success'] = False
        return result
    
    def _kill_specific_process(self, pid, result):
        """Kill a specific process by its ID number"""
        try:
            proc = psutil.Process(pid)
            proc_name = proc.name()
            proc.terminate()
            result['details'].append(f"Killed process: {proc_name} (PID: {pid})")
            result['success'] = True
        except Exception as e:
            result['details'].append(f"Failed to kill process {pid}: {e}")
            result['success'] = False
        return result
    
    def get_report(self):
        """Get summary of everything we fixed"""
        if not self.actions_taken:
            return "No actions taken"
        
        report = []
        report.append("\n" + "=" * 60)
        report.append("REMEDIATION REPORT")
        report.append("=" * 60)
        
        successful = sum(1 for a in self.actions_taken if a['success'])
        
        report.append(f"\nTotal actions: {len(self.actions_taken)}")
        report.append(f"Successful: {successful}")
        report.append(f"Failed: {len(self.actions_taken) - successful}")
        
        for action in self.actions_taken:
            status = "✅" if action['success'] else "❌"
            report.append(f"\n{status} {action['timestamp'].strftime('%H:%M:%S')} - {action['action']}")
            for detail in action['details']:
                report.append(f"   {detail}")
        
        return '\n'.join(report)


class AutoRemediationSystem:
    """
    This is the BRAIN that puts everything together
    It runs: Detect → Analyze → Fix → Verify
    """
    
    def __init__(self):
        self.detector = ProblemDetector()
        self.analyzer = AIAnalyzer()
        self.remediator = RemediationEngine()
        self.run_count = 0
    
    def run_cycle(self):
        """
        Run one complete cycle of:
        1. Detect problems
        2. Analyze with AI
        3. Fix problems
        4. Verify fix
        """
        print("\n" + "=" * 60)
        self.run_count += 1
        print(f"REMEDIATION CYCLE #{self.run_count}")
        print("=" * 60)
        
        # STEP 1: Detect problems
        print("\n🔍 Step 1: Detecting problems...")
        problems = self.detector.detect_all()
        
        if not problems:
            print("✅ No problems detected!")
            return {'action': 'none', 'problems': []}
        
        print(f"⚠️ Found {len(problems)} problem(s):")
        for problem in problems:
            print(f"  - {problem['type']}: {problem['details']}")
        
        # STEP 2: Analyze with AI
        print("\n🤖 Step 2: AI Analysis...")
        decision = self.analyzer.analyze(problems)
        
        print(f"  Analysis: {decision.get('analysis', 'Analyzing...')}")
        print(f"  Explanation: {decision.get('explanation', 'No explanation')}")
        if 'confidence' in decision:
            print(f"  AI Confidence: {decision['confidence'] * 100:.1f}%")
        
        # STEP 3: Fix the problem
        if decision['action'] != 'none':
            print(f"\n🔧 Step 3: Applying fix...")
            result = self.remediator.remediate(
                decision['action'], 
                decision.get('problem', {})
            )
            
            # STEP 4: Verify fix worked
            print("\n📊 Step 4: Verifying fix...")
            time.sleep(2)
            
            new_problems = self.detector.detect_all()
            if len(new_problems) < len(problems):
                print("✅ Fix successful! Problems reduced.")
            else:
                print("⚠️ Problems persist. Manual intervention may be needed.")
        else:
            print("\n📝 No fix needed. Logging for review.")
        
        return {
            'action': decision['action'],
            'problems_found': len(problems),
            'decision': decision
        }


def main():
    """
    Main function - runs when you start the program
    """
    print("=" * 60)
    print("🤖 AI-POWERED AUTO-REMEDIATION SYSTEM")
    print("=" * 60)
    print("\nThis system automatically:")
    print("  1. Detects system problems")
    print("  2. Analyzes them with AI")
    print("  3. Automatically fixes them")
    print("  4. Verifies the fix worked")
    
    # Create the system
    system = AutoRemediationSystem()
    
    # Run 3 monitoring cycles
    print("\n" + "=" * 60)
    print("RUNNING MONITORING CYCLES")
    print("=" * 60)
    
    for i in range(3):
        system.run_cycle()
        time.sleep(3)  # Wait 3 seconds between cycles
    
    # Print final report
    print(system.remediator.get_report())
    
    print("\n" + "=" * 60)
    print("✅ SYSTEM COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()