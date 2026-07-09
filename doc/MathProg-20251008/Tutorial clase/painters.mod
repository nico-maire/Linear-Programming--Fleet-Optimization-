############################################################
# SETS
############################################################
set WORKERS;
set HOUSES;

############################################################
# PARAMS
############################################################
param LABOR_COST{i in WORKERS, j in HOUSES};
param MAX_WORK{i in WORKERS};
param PAINT_TIME{i in HOUSES};

############################################################
# VARIABLES
############################################################
var assigned_work{i in WORKERS, j in HOUSES}, integer, >= 0;

############################################################
# OBJECTIVE
############################################################
minimize COST:
    sum{i in WORKERS, j in HOUSES} LABOR_COST[i, j] * assigned_work[i, j];

############################################################
# CONSTRAINTS
############################################################
s.t. max_work{i in WORKERS}:
    sum{j in HOUSES} assigned_work[i, j] <= MAX_WORK[i];

s.t. all_houses_are_painted{i in HOUSES}:
    sum{j in WORKERS} assigned_work[j, i] = PAINT_TIME[i];


############################################################
# SOLVE AND PRINT SOLUTION
############################################################
solve;
printf {i in WORKERS, j in HOUSES: assigned_work[i, j]} "%s pinta %s horas en %s \n", i, assigned_work[i,j], j;
display COST;
end;