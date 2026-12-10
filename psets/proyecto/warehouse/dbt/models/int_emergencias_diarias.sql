select fecha, sum(n_emergencias) as emergencias
from {{ ref('stg_emergencias') }}
group by fecha
