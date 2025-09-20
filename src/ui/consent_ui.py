"""
Streamlit Consent UI Components
Handles user consent interface for data access
"""

import streamlit as st
from typing import Dict, Any, List
import json

class ConsentUI:
    """Streamlit UI components for consent management"""
    
    def __init__(self):
        self.consent_key = "consent_state"
        self.consent_history_key = "consent_history"
    
    def display_consent_request(self, consent_data: Dict[str, Any]) -> str:
        """Display consent request and return user response"""
        
        # Store consent data in session state
        st.session_state[self.consent_key] = consent_data
        
        # Display consent request
        st.markdown("---")
        st.markdown("### 🔒 Data Access Consent Required")
        
        # Query information
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Query Intent:**")
            st.info(consent_data.get("query_intent", "Unknown"))
            
            st.markdown("**Data Sensitivity:**")
            sensitivity = consent_data.get("data_sensitivity", "medium")
            if sensitivity == "low":
                st.success(f"🟢 {sensitivity.upper()}")
            elif sensitivity == "medium":
                st.warning(f"🟡 {sensitivity.upper()}")
            elif sensitivity == "high":
                st.error(f"🔴 {sensitivity.upper()}")
            else:
                st.error(f"🚨 {sensitivity.upper()}")
        
        with col2:
            st.markdown("**Tables to Access:**")
            tables = consent_data.get("required_tables", [])
            for table in tables:
                st.code(f"📊 {table}")
            
            st.markdown("**Columns Required:**")
            columns = consent_data.get("required_columns", [])
            for col in columns:
                st.code(f"📋 {col}")
        
        # Consent options
        st.markdown("**What this means:**")
        st.markdown(f"- You're requesting access to **{sensitivity}** sensitivity data")
        st.markdown(f"- This includes information from **{len(tables)}** table(s)")
        st.markdown(f"- The query will analyze **{len(columns)}** specific data points")
        
        # Action buttons
        st.markdown("**Your options:**")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("✅ Approve", key="approve_btn", type="primary"):
                return "APPROVE"
        
        with col2:
            if st.button("❌ Deny", key="deny_btn"):
                return "DENY"
        
        with col3:
            if st.button("🔧 Modify", key="modify_btn"):
                return "MODIFY"
        
        with col4:
            if st.button("⏹️ Cancel", key="cancel_btn"):
                return "CANCEL"
        
        # Manual input option
        st.markdown("**Or type your response:**")
        manual_response = st.text_input(
            "Enter: APPROVE, DENY, MODIFY, or CANCEL",
            key="manual_consent_input",
            placeholder="Type your response here..."
        )
        
        if manual_response:
            return manual_response.upper().strip()
        
        return ""
    
    def display_consent_result(self, consent_result: Dict[str, Any]) -> None:
        """Display the result of consent processing"""
        
        status = consent_result.get("consent_status", "unknown")
        reason = consent_result.get("consent_reason", "")
        
        st.markdown("---")
        
        if status == "approved":
            st.success("✅ **Access Approved**")
            st.info(f"**Reason:** {reason}")
            st.markdown("Query will be executed with full access to requested data.")
            
        elif status == "denied":
            st.error("❌ **Access Denied**")
            st.warning(f"**Reason:** {reason}")
            st.markdown("Query execution blocked. No data will be accessed.")
            
        elif status == "cancelled":
            st.warning("⏹️ **Request Cancelled**")
            st.info(f"**Reason:** {reason}")
            st.markdown("Query request has been cancelled by user.")
            
        elif status == "modify":
            st.info("🔧 **Modification Requested**")
            st.markdown("Alternative query suggestions:")
            
            alternatives = consent_result.get("alternative_suggestions", [])
            for i, alt in enumerate(alternatives, 1):
                st.markdown(f"**Option {i}:**")
                st.markdown(alt)
                st.markdown("---")
                
        else:
            st.error("🚨 **Error Processing Consent**")
            st.error(f"**Error:** {reason}")
    
    def display_consent_history(self) -> None:
        """Display consent history for the session"""
        
        if self.consent_history_key not in st.session_state:
            st.session_state[self.consent_history_key] = []
        
        history = st.session_state[self.consent_history_key]
        
        if history:
            st.markdown("### 📋 Consent History")
            
            for i, consent_record in enumerate(history, 1):
                with st.expander(f"Consent #{i} - {consent_record.get('timestamp', 'Unknown')}"):
                    st.markdown(f"**Status:** {consent_record.get('status', 'Unknown')}")
                    st.markdown(f"**Query:** `{consent_record.get('query', 'Unknown')}`")
                    st.markdown(f"**Sensitivity:** {consent_record.get('sensitivity', 'Unknown')}")
                    st.markdown(f"**Reason:** {consent_record.get('reason', 'Unknown')}")
    
    def add_to_consent_history(self, consent_result: Dict[str, Any], query: str) -> None:
        """Add consent decision to history"""
        
        if self.consent_history_key not in st.session_state:
            st.session_state[self.consent_history_key] = []
        
        import datetime
        
        consent_record = {
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": consent_result.get("consent_status", "unknown"),
            "query": query,
            "sensitivity": consent_result.get("data_sensitivity", "unknown"),
            "reason": consent_result.get("consent_reason", ""),
            "tables": consent_result.get("required_tables", []),
            "columns": consent_result.get("required_columns", [])
        }
        
        st.session_state[self.consent_history_key].append(consent_record)
    
    def get_consent_summary(self) -> Dict[str, Any]:
        """Get summary of consent decisions for the session"""
        
        if self.consent_history_key not in st.session_state:
            return {
                "total_requests": 0,
                "approved": 0,
                "denied": 0,
                "cancelled": 0,
                "modified": 0
            }
        
        history = st.session_state[self.consent_history_key]
        
        summary = {
            "total_requests": len(history),
            "approved": len([h for h in history if h.get("status") == "approved"]),
            "denied": len([h for h in history if h.get("status") == "denied"]),
            "cancelled": len([h for h in history if h.get("status") == "cancelled"]),
            "modified": len([h for h in history if h.get("status") == "modify"])
        }
        
        return summary
    
    def display_consent_summary(self) -> None:
        """Display consent summary in sidebar"""
        
        summary = self.get_consent_summary()
        
        st.sidebar.markdown("### 📊 Consent Summary")
        st.sidebar.metric("Total Requests", summary["total_requests"])
        
        col1, col2 = st.sidebar.columns(2)
        with col1:
            st.sidebar.metric("Approved", summary["approved"])
            st.sidebar.metric("Denied", summary["denied"])
        
        with col2:
            st.sidebar.metric("Cancelled", summary["cancelled"])
            st.sidebar.metric("Modified", summary["modified"])
        
        # Approval rate
        if summary["total_requests"] > 0:
            approval_rate = (summary["approved"] / summary["total_requests"]) * 100
            st.sidebar.metric("Approval Rate", f"{approval_rate:.1f}%")
    
    def clear_consent_history(self) -> None:
        """Clear consent history"""
        if self.consent_history_key in st.session_state:
            st.session_state[self.consent_history_key] = []
        st.success("Consent history cleared!")
    
    def export_consent_history(self) -> str:
        """Export consent history as JSON"""
        
        if self.consent_history_key not in st.session_state:
            return "[]"
        
        history = st.session_state[self.consent_history_key]
        return json.dumps(history, indent=2)