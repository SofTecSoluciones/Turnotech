"""
Utilidades para generación de reportes (PDF y Excel)
"""
from flask import make_response
from models import Turno, User, db
from datetime import datetime, timedelta
import io
import csv

def generar_reporte_excel(turnos, fecha_inicio=None, fecha_fin=None):
    """Generar reporte en formato Excel (CSV)"""
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Encabezados
    writer.writerow([
        'Número Turno', 'Tipo Documento', 'Documento', 'Motivo',
        'Prioridad', 'Estado', 'Hora Creación', 'Hora Inicio',
        'Hora Fin', 'Tiempo Espera (seg)', 'Tiempo Atención (seg)',
        'Operario'
    ])
    
    # Datos
    for turno in turnos:
        operario_nombre = turno.operario.nombre if turno.operario else 'N/A'
        writer.writerow([
            turno.numero_turno,
            turno.tipo_documento,
            turno.documento,
            turno.motivo,
            'Sí' if turno.prioridad else 'No',
            turno.estado,
            turno.hora_creacion.strftime('%Y-%m-%d %H:%M:%S') if turno.hora_creacion else '',
            turno.hora_inicio.strftime('%Y-%m-%d %H:%M:%S') if turno.hora_inicio else '',
            turno.hora_fin.strftime('%Y-%m-%d %H:%M:%S') if turno.hora_fin else '',
            turno.calcular_tiempo_espera(),
            turno.calcular_tiempo_atencion(),
            operario_nombre
        ])
    
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = f'attachment; filename=reporte_turnos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    
    return response

def generar_reporte_pdf(turnos, fecha_inicio=None, fecha_fin=None):
    """Generar reporte en formato PDF"""
    try:
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.lib import colors
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        
        # Estilos
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        # Título
        elements.append(Paragraph('Reporte de Turnos', title_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Información del reporte
        info_text = f"<b>Fecha de generación:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>"
        if fecha_inicio:
            info_text += f"<b>Desde:</b> {fecha_inicio.strftime('%Y-%m-%d')}<br/>"
        if fecha_fin:
            info_text += f"<b>Hasta:</b> {fecha_fin.strftime('%Y-%m-%d')}<br/>"
        info_text += f"<b>Total de registros:</b> {len(turnos)}"
        
        elements.append(Paragraph(info_text, styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Tabla de datos
        data = [['Turno', 'Documento', 'Motivo', 'Prioridad', 'Estado', 'Hora Creación']]
        
        for turno in turnos[:100]:  # Limitar a 100 registros por página
            prioridad = 'Sí' if turno.prioridad else 'No'
            hora_creacion = turno.hora_creacion.strftime('%Y-%m-%d %H:%M') if turno.hora_creacion else ''
            data.append([
                turno.numero_turno,
                f"{turno.tipo_documento} {turno.documento}",
                turno.motivo[:30],  # Truncar si es muy largo
                prioridad,
                turno.estado,
                hora_creacion
            ])
        
        table = Table(data, colWidths=[1.2*inch, 1.5*inch, 1.5*inch, 0.8*inch, 1*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
        ]))
        
        elements.append(table)
        
        # Construir PDF
        doc.build(elements)
        buffer.seek(0)
        
        response = make_response(buffer.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=reporte_turnos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        
        return response
    except ImportError:
        # Si reportlab no está instalado, retornar error
        from flask import jsonify
        return jsonify({'error': 'reportlab no está instalado. Instale con: pip install reportlab'}), 500

