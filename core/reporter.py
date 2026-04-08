import json
try:
    from tabulate import tabulate
except ImportError:
    tabulate = None

class ReportEngine:
    def __init__(self, format_type, output_file=None):
        self.format_type = format_type
        self.output_file = output_file

    def generate(self, data):
        if self.format_type == 'json':
            self._generate_json(data)
        elif self.format_type == 'table':
            self._generate_table(data)

    def _generate_json(self, data):
        output = json.dumps(data, indent=4)
        if self.output_file:
            with open(self.output_file, 'w') as f:
                f.write(output)
            print(f"[*] JSON report saved to {self.output_file}")
        else:
            print(output)

    def _generate_table(self, data):
        if not tabulate:
            print("[!] 'tabulate' library not found. Falling back to JSON.")
            self._generate_json(data)
            return

        output_lines = []
        for section, results in data.items():
            if not results:
                continue
            
            # Format the section header
            output_lines.append(f"\n=== {section.replace('_', ' ')} ===")
            
            headers = ["Control ID", "Status", "Control Name", "Details"]
            table_data = []
            
            for res in results:
                if res.get("Status") == "ERROR":
                    table_data.append(["ERROR", "ERROR", res.get("Module", "Unknown"), res.get("Details", "N/A")])
                else:
                    # Truncate long descriptions/details so the table doesn't break the terminal width
                    desc = res.get("Description", "N/A")
                    desc = desc[:50] + "..." if len(desc) > 50 else desc
                    
                    details = str(res.get("Details", "N/A"))
                    details = details[:60] + "..." if len(details) > 60 else details
                    
                    table_data.append([
                        res.get("Control_ID", "N/A"),
                        res.get("Status", "UNKNOWN"),
                        desc,
                        details
                    ])
            
            # Generate the grid
            table_str = tabulate(table_data, headers=headers, tablefmt="grid")
            output_lines.append(table_str)

        final_output = "\n".join(output_lines)
        
        if self.output_file:
            with open(self.output_file, 'w') as f:
                f.write(final_output)
            print(f"[*] Table report saved to {self.output_file}")
        else:
            print(final_output)