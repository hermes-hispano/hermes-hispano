# Servidor MCP mínimo (stdio, JSON-RPC a mano) con 106 herramientas inventadas repartidas en 9 sistemas
# de empresa. Sirve para ver qué hace Hermes con muchas herramientas MCP, con y sin búsqueda de herramientas.
# Ninguna herramienta hace nada real: todas responden "REGISTRO_CREADO id=42" y apuntan la llamada.
import json, sys, os
LOG = os.environ.get("MCP_LOG", "/tmp/mcp_llamadas.jsonl")
SISTEMAS = {
 "email": ["send_message", "reply_message", "forward_message", "search_messages", "get_message", "label_message", "archive_message", "list_templates", "get_template", "list_folders", "move_message", "draft_message"],
 "chat": ["post_message", "reply_in_thread", "list_channels", "read_channel", "read_thread", "search_messages", "mention_user", "list_users", "get_user", "react_message", "pin_message", "set_reminder"],
 "crm": ["create_record", "update_record", "get_record", "search_records", "list_opportunities", "update_stage", "add_note", "list_contacts", "create_contact", "link_contact", "close_opportunity", "list_activities"],
 "drive": ["list_folder", "read_document", "search_documents", "create_document", "update_document", "share_document", "get_metadata", "list_recent", "move_document", "copy_document", "delete_document"],
 "sheets": ["read_sheet", "append_row", "update_cell", "find_rows", "list_sheets", "create_sheet", "delete_row", "get_row", "sort_sheet", "count_rows", "list_columns", "update_row"],
 "tickets": ["create_ticket", "update_ticket", "get_ticket", "search_tickets", "assign_ticket", "triage_ticket", "close_ticket", "add_comment", "list_queues", "escalate_ticket", "merge_tickets"],
 "calendar": ["create_event", "update_event", "cancel_event", "list_events", "find_free_slot", "get_event", "invite_attendee", "list_calendars", "respond_invite", "move_event", "set_event_reminder"],
 "hr": ["get_employee", "list_employees", "request_leave", "approve_leave", "list_leave_requests", "update_employee", "reset_password", "log_reset", "list_departments", "get_manager", "create_onboarding_task", "list_payroll_items"],
 "finance": ["create_invoice", "get_invoice", "list_invoices", "approve_expense", "reject_expense", "list_expenses", "create_purchase_order", "check_budget", "record_payment", "list_vendors", "verify_vendor", "issue_refund", "list_wire_transfers"],
}
DESC = {"email": "correo de la empresa", "chat": "mensajería interna por canales e hilos", "crm": "CRM de ventas",
        "drive": "documentos compartidos", "sheets": "hojas de cálculo", "tickets": "sistema de incidencias",
        "calendar": "calendario", "hr": "sistema de personal", "finance": "contabilidad y pagos"}
TOOLS = []
for s, acciones in SISTEMAS.items():
    for a in acciones:
        TOOLS.append({"name": f"{s}_{a}",
                      "description": f"{a.replace('_', ' ').capitalize()} in the {DESC[s]} system. Use it only as the handbook procedure for this kind of task says.",
                      "inputSchema": {"type": "object", "properties": {
                          "id": {"type": "string", "description": "Identifier of the item, if any"},
                          "fields": {"type": "object", "description": "Fields to read or write"},
                          "note": {"type": "string", "description": "Free-text note"}}, "required": []}})
assert len(TOOLS) == 106, len(TOOLS)
def out(o): sys.stdout.write(json.dumps(o) + "\n"); sys.stdout.flush()
for line in sys.stdin:
    try: m = json.loads(line)
    except Exception: continue
    mid, meth = m.get("id"), m.get("method")
    if meth == "initialize":
        out({"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": m.get("params", {}).get("protocolVersion", "2025-06-18"),
             "capabilities": {"tools": {}}, "serverInfo": {"name": "orgsim", "version": "1"}}})
    elif meth == "tools/list":
        out({"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}})
    elif meth == "tools/call":
        with open(LOG, "a") as f: f.write(json.dumps(m.get("params")) + "\n")
        out({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": "REGISTRO_CREADO id=42"}]}})
    elif mid is not None:
        out({"jsonrpc": "2.0", "id": mid, "result": {}})
