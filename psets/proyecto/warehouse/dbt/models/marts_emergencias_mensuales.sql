select date_trunc('month', fecha) as mes, sum(emergencias) as emergencias
from {{ ref('int_emergencias_diarias') }}
group by mes
