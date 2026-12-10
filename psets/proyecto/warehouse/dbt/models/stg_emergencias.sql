select
    cast(fecha as date) as fecha,
    cod_canton,
    n_emergencias,
    concat(cast(fecha as varchar), '|', cod_canton) as id_canton_dia
from raw_emergencias
