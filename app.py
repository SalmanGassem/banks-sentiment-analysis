import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.graph_objects as go
import pandas as pd

# Ensure the 'date_time' column is in datetime format (using your DataFrame)
df = pd.read_csv('all-banks.csv')  # replace with your DataFrame
df['date_time'] = pd.to_datetime(df['date_time'])
df['year_month'] = df['date_time'].dt.to_period('M').astype(str)

# Filter the data for the year 2024
df_2024 = df[df['date_time'].dt.year == 2024]
df_2024['quarter'] = df_2024['date_time'].dt.to_period('Q').astype(str)

# Define the list of banks for the dropdown
banks = ['sab', 'alinma', 'riyad', 'snb', 'alrajihi', 'anb']

# Initialize the Dash app
app = dash.Dash(__name__)

# Define the layout of the app
app.layout = html.Div([
    html.H1("Distribution of Ratings Dashboard (2024)"),
    
    # Dropdown menu for bank selection
    dcc.Dropdown(
        id='bank-dropdown',
        options=[{'label': bank.upper(), 'value': bank} for bank in banks],
        value='anb',  # Default value
        clearable=False,
        style={'width': '50%'}
    ),
    
    # Dropdown menu for distribution type selection (monthly or quarterly)
    dcc.Dropdown(
        id='distribution-dropdown',
        options=[
            {'label': 'Quarterly Distribution', 'value': 'quarter'},
            {'label': 'Monthly Distribution', 'value': 'month'}
        ],
        value='quarter',  # Default value
        clearable=False,
        style={'width': '50%'}
    ),
    
    # Graph to display the filtered data
    dcc.Graph(id='ratings-bar-chart')
])

# Define the callback to update the graph based on the selected bank and distribution type
@app.callback(
    Output('ratings-bar-chart', 'figure'),
    Input('bank-dropdown', 'value'),
    Input('distribution-dropdown', 'value')
)
def update_graph(selected_bank, distribution_type):
    return create_graph_for_bank(selected_bank, distribution_type)

# Function to generate the graph for a specific bank and distribution type
def create_graph_for_bank(selected_bank, distribution_type):
    # Filter the DataFrame for 2024 and the selected bank
    df_plot = df_2024[df_2024['bank'] == selected_bank].copy()

    if distribution_type == 'quarter':
        # Group by quarter and get the distribution of ratings
        grouped_ratings = df_plot.groupby(['quarter', 'rating']).size().reset_index(name='count')
        x_axis = 'quarter'
        title = f'Quarterly Distribution of Ratings for {selected_bank.upper()} (2024)'
    else:
        # Group by month and get the distribution of ratings
        grouped_ratings = df_plot.groupby(['year_month', 'rating']).size().reset_index(name='count')
        x_axis = 'year_month'
        title = f'Monthly Distribution of Ratings for {selected_bank.upper()} (2024)'

    # Create the Plotly figure
    fig = go.Figure()

    # Define the custom colors
    colors = ['crimson', 'orange', 'yellow', 'lightgreen', 'skyblue']

    # Add bars for each rating value
    for i, rating in enumerate(sorted(grouped_ratings['rating'].unique())):
        filtered_df = grouped_ratings[grouped_ratings['rating'] == rating]
        fig.add_trace(go.Bar(
            x=filtered_df[x_axis],
            y=filtered_df['count'],
            name=f'Rating {rating}',
            marker_color=colors[i]
        ))

    # Add vertical lines only for monthly graphs (at each quarter)
    if distribution_type == 'month':
        quarters_start = ['2024-01', '2024-04', '2024-07', '2024-10']  # Start of each quarter
        for quarter_start in quarters_start:
            fig.add_vline(x=quarter_start, line_width=2, line_dash="dash", line_color="gray")
        
        # Add invisible trace for the vertical line legend
        fig.add_trace(go.Scatter(
            x=[None], y=[None], mode='lines', 
            line=dict(color='gray', width=2, dash='dash'),
            showlegend=True, 
            name='Quarterly Line'
        ))

    # Update layout
    fig.update_layout(
        title=title,
        xaxis_title='Period',
        yaxis_title='Number of Ratings',
        barmode='stack'
    )

    return fig

# Run the app
if __name__ == '__main__':
    app.run_server(debug=True)
